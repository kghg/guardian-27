"""Development-only candidate quarantine. No install, extraction, execution or activation."""
import argparse, base64, hashlib, json, os, pathlib, re, ssl, sys, tempfile, time
import urllib.parse as u, urllib.request as req
import monitor as m

MAX_FILE=256*1024*1024
MAX_TOTAL=512*1024*1024
MAX_FILES=12
NAME=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,179}\Z")
HEX40=re.compile(r"[a-f0-9]{40}\Z")
HOSTS={"pypi":{"files.pythonhosted.org"}, "npm":{"registry.npmjs.org"},
       "github":{"github.com","release-assets.githubusercontent.com","objects.githubusercontent.com"},
       "git":{"raw.githubusercontent.com"},
       "hf":{"huggingface.co","cdn-lfs.huggingface.co","cdn-lfs-us-1.huggingface.co",
             "cas-bridge.xethub.hf.co"}}
GATES=["publisher_provenance_and_license","complete_platform_sbom_and_advisories",
       "reproducible_isolated_build","runtime_policy_equivalence",
       "full_regression_and_accuracy","performance_memory_battery",
       "installed_target_devices","owner_approval_and_rollback"]

def name(s):
    if not isinstance(s,str) or not NAME.fullmatch(s) or s in (".",".."):
        raise ValueError("unsafe artifact name")
    return s

def url_check(url, kind):
    if not isinstance(url,str) or len(url)>16384 or any(ord(c)<33 for c in url) or "\\" in url:
        raise ValueError("invalid URL")
    p=u.urlsplit(url)
    if p.scheme!="https" or p.hostname not in HOSTS[kind] or p.username is not None or p.password is not None or p.port not in (None,443) or p.fragment:
        raise ValueError("unapproved artifact endpoint")
    return url

class OversizedArtifact(ValueError):
    """A valid advertised size exceeds the hard cap. Never open this file."""
    def __init__(self, filename, size):
        super().__init__("artifact size outside budget")
        self.filename = filename
        self.size = size


def entry(kind, component, version, filename, url, algo, digest, size=None):
    m.safe_id(component); m.safe_id(version); name(filename); url_check(url,kind)
    lengths={"sha256":64,"sha512":128,"git-sha1":40}
    if algo not in lengths or not isinstance(digest,str) or not re.fullmatch("[a-f0-9]{%d}"%lengths[algo],digest):
        raise ValueError("invalid published digest")
    if size is not None and (type(size) is not int or size<=0):
        raise ValueError("artifact size outside budget")
    if size is not None and size > MAX_FILE:
        raise OversizedArtifact(filename, size)
    if algo=="git-sha1" and (kind!="git" or size is None):
        raise ValueError("git blob requires length")
    if algo != {"pypi":"sha256","npm":"sha512","github":"sha256","git":"git-sha1","hf":"sha256"}.get(kind): raise ValueError("invalid digest for source")
    return dict(kind=kind,component=component,version=version,filename=filename,
                url=url,algorithm=algo,digest=digest,size=size)

def repo_name(value):
    if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",value) or any(x in (".","..") for x in value.split("/")):
        raise ValueError("invalid repository identity")
    return value

def package_plan(pkg,query=m.api):
    n=m.safe_id(pkg["name"]); eco=pkg["ecosystem"]
    if eco=="PyPI":
        d=query("https://pypi.org/pypi/"+u.quote(n,safe="")+"/json")
        v=m.safe_id(d["info"]["version"])
        if m.package_key(eco,d["info"]["name"])!=m.package_key(eco,n): raise ValueError("package identity")
        if v==pkg.get("version"): return []
        rows=d["urls"]
        if not isinstance(rows,list): raise ValueError("invalid package files")
        # Source plus exact portable/current Linux reference wheel if available.
        choices=[]
        for row in rows:
            if row.get("yanked") is not False: continue
            f=name(row["filename"])
            if row["packagetype"]=="sdist" or (row["packagetype"]=="bdist_wheel" and
                (f.endswith("-py3-none-any.whl") or ("cp313" in f and "manylinux" in f and "x86_64" in f))):
                choices.append(row)
        choices.sort(key=lambda x:(x["packagetype"]!="sdist",x["filename"]))
        result=[]
        seen=set()
        for row in choices:
            k=row["packagetype"]
            if k in seen: continue
            result.append(entry("pypi",n,v,row["filename"],row["url"],"sha256",row["digests"]["sha256"],row["size"]))
            seen.add(k)
        if not result: raise ValueError("no matching non-yanked source/wheel")
        return result
    if eco=="npm":
        d=query("https://registry.npmjs.org/"+u.quote(n,safe="")+"/latest")
        v=m.safe_id(d["version"])
        if d["name"]!=n: raise ValueError("package identity")
        if v==pkg.get("version"): return []
        dist=d["dist"]; integrity=dist["integrity"]
        if not isinstance(integrity,str) or not integrity.startswith("sha512-"): raise ValueError("strong npm digest unavailable")
        h=base64.b64decode(integrity[7:],validate=True).hex()
        url=dist["tarball"]
        return [entry("npm",n,v,u.urlsplit(url).path.rsplit("/",1)[-1],url,"sha512",h)]
    raise ValueError("unsupported ecosystem")

def source_plan(s,query=m.api):
    kind=s["kind"]; ident=m.safe_id(s["id"])
    if kind=="hf" and s.get("assets"):
        repo=repo_name(s["repo"])
        d=query("https://huggingface.co/api/models/"+repo+"?blobs=true")
        rev=d["sha"]
        if not HEX40.fullmatch(rev): raise ValueError("unpinned model revision")
        if d.get("id",d.get("modelId"))!=repo: raise ValueError("model identity")
        rows={}
        for x in d["siblings"]:
            k=x["rfilename"]
            if k in rows: raise ValueError("duplicate asset")
            rows[k]=x
        out=[]
        for old in s["assets"]:
            f=name(old["name"]); row=rows[f]; lfs=row["lfs"]; h=lfs["sha256"]
            if h!=old["sha256"]:
                out.append(entry("hf",ident,rev,f,"https://huggingface.co/"+repo+"/resolve/"+rev+"/"+u.quote(f), "sha256",h,lfs["size"]))
        return out
    if kind=="github_release" and s.get("stage_assets"):
        repo=repo_name(s["repo"]); d=query("https://api.github.com/repos/"+repo+"/releases/latest")
        if d.get("draft") is not False or d.get("prerelease") is not False: raise ValueError("not stable release")
        v=m.safe_id(d["tag_name"])
        if v==s.get("version"): return []
        out=[]
        for row in d["assets"]:
            f=name(row["name"])
            if f not in s["stage_assets"]: continue
            if row.get("state")!="uploaded" or not row["digest"].startswith("sha256:"): raise ValueError("asset digest unavailable")
            url=row["browser_download_url"]
            expected="https://github.com/"+repo+"/releases/download/"+u.quote(v,safe="")+"/"+u.quote(f,safe="")
            if url!=expected: raise ValueError("release asset URL mismatch")
            out.append(entry("github",ident,v,f,url,"sha256",row["digest"][7:],row["size"]))
        if not out: raise ValueError("configured release asset absent")
        return out
    if kind=="github_commit":
        repo=repo_name(s["repo"]); path=s["path"]
        if not isinstance(path,str) or any(not NAME.fullmatch(x) or x in (".","..") for x in path.split("/")): raise ValueError("unsafe repo path")
        rev=query("https://api.github.com/repos/"+repo+"/commits?"+u.urlencode({"path":path,"per_page":1}))[0]["sha"]
        if not HEX40.fullmatch(rev): raise ValueError("invalid commit")
        d=query("https://api.github.com/repos/"+repo+"/contents/"+u.quote(path,safe="/")+"?ref="+rev)
        if d["type"]!="file" or d["path"]!=path: raise ValueError("file identity mismatch")
        if d["sha"]==s.get("git_blob_sha1"): return []
        return [entry("git",ident,rev,path.split("/")[-1],"https://raw.githubusercontent.com/"+repo+"/"+rev+"/"+u.quote(path,safe="/"),"git-sha1",d["sha"],d["size"])]
    return None # manual or metadata only; never guess an artifact

class Redirect(req.HTTPRedirectHandler):
    def __init__(self,kind): self.kind=kind
    def redirect_request(self,r,fp,code,msg,headers,newurl):
        if self.kind not in ("github","hf"): raise ValueError("redirect forbidden")
        url_check(newurl,self.kind)
        return super().redirect_request(r,fp,code,msg,headers,newurl)

def open_artifact(e):
    opener=req.build_opener(req.ProxyHandler({}),Redirect(e["kind"]),req.HTTPSHandler(context=ssl.create_default_context()))
    return opener.open(req.Request(url_check(e["url"],e["kind"]),headers={"User-Agent":"filter-quarantine/1","Accept-Encoding":"identity"}),timeout=12)

def stage(e,out,remaining=MAX_TOTAL,opener=open_artifact):
    e=entry(e["kind"],e["component"],e["version"],e["filename"],e["url"],e["algorithm"],e["digest"],e["size"])
    limit=min(MAX_FILE,remaining)
    if limit<=0 or (e["size"] is not None and e["size"]>limit): raise ValueError("run budget exhausted")
    digest=hashlib.new("sha1" if e["algorithm"]=="git-sha1" else e["algorithm"])
    if e["algorithm"]=="git-sha1": digest.update(("blob %d\0"%e["size"]).encode())
    local=hashlib.sha256(); count=0; deadline=time.monotonic()+90
    # Generated names, never remote path; a private new run directory is mandatory.
    fd,tmp=tempfile.mkstemp(prefix=".partial-",dir=out)
    try:
        with os.fdopen(fd,"wb") as f, opener(e) as response:
            if response.status!=200: raise ValueError("HTTP status")
            if response.headers.get("Content-Encoding","identity")!="identity": raise ValueError("unexpected content encoding")
            length=response.headers.get("Content-Length")
            if length is not None and (not length.isdecimal() or int(length)>limit or (e["size"] is not None and int(length)!=e["size"])):
                raise ValueError("content length")
            while True:
                if time.monotonic()>deadline: raise TimeoutError("artifact deadline")
                data=getattr(response,"read1",response.read)(min(1024*1024,limit-count+1))
                if not data: break
                count+=len(data)
                if count>limit: raise ValueError("artifact exceeds budget")
                f.write(data); digest.update(data); local.update(data)
            if time.monotonic()>deadline: raise TimeoutError("artifact deadline")
            if not count or (length is not None and count!=int(length)) or (e["size"] is not None and count!=e["size"]) or digest.hexdigest()!=e["digest"]: raise ValueError("digest or size mismatch")
            f.flush(); os.fsync(f.fileno())
        path=out/(local.hexdigest()+".quarantine")
        # Never overwrite any prior data, including same-digest file.
        os.link(tmp,path)
        return {"component":e["component"],"version":e["version"],"filename":e["filename"],
                "published_algorithm":e["algorithm"],"published_digest":e["digest"],
                "sha256":local.hexdigest(),"bytes":count,"file":path.name,
                "status":"QUARANTINED_NOT_APPROVED","pending_gates":GATES}
    finally:
        os.unlink(tmp)

def run(root,destination,weekly=False,download=False,query=m.api,opener=open_artifact):
    root=root.resolve(); destination=destination.absolute()
    if destination.resolve()!=destination or destination.is_relative_to(root): raise ValueError("quarantine must be outside checkout, with no symlinks")
    # Caller controls parent, no world-readable run, never reuse or overwrite previous run.
    destination.mkdir(mode=0o700,parents=False,exist_ok=False)
    reg=json.loads((root/"maintenance/registry.json").read_text())
    plan=[]; status=[]
    packages=m.version_candidates(reg,root)
    packages.sort(key=lambda p:(p["name"].lower() not in ("pillow","opencv-python-headless"),p["name"]))
    sources=[s for s in reg["sources"] if weekly or s["id"] in ("Brotli","Pillow","OpenCV","FFmpeg","Node.js","domain-corpus")]
    for item,fn in [(p,package_plan) for p in packages]+[(s,source_plan) for s in sources]:
        ident=item.get("id",item.get("name"))
        try:
            rows=fn(item,query)
            status.append({"component":ident,"status":"METADATA_OR_MANUAL_ONLY" if rows is None else "CANDIDATE_FOUND" if rows else "NO_CHANGE_REPORTED"})
            plan.extend(rows or [])
        except OversizedArtifact as ex:
            # Block this component as a unit, without silently substituting a
            # different ABI, version or source for the selected artifact.
            status.append({"component": ident, "status": "BLOCKED_SIZE",
                           "filename": ex.filename, "bytes": ex.size, "limit_bytes": MAX_FILE})
        except Exception as ex: status.append({"component":ident,"status":"ERROR","error_type":type(ex).__name__})
    results=[]; spent=0; attempted=0
    if download:
        for e in plan:
            if attempted>=MAX_FILES or spent>=MAX_TOTAL:
                results.append({"component":e["component"],"status":"DEFERRED_BUDGET"}); continue
            attempted+=1
            # Reserve maximum possible bytes even on error, to bound total transfer.
            reserve=e["size"] if e["size"] is not None else MAX_FILE
            if reserve>MAX_TOTAL-spent:
                results.append({"component":e["component"],"status":"DEFERRED_BUDGET"}); continue
            spent+=reserve
            try: results.append(stage(e,destination,reserve,opener))
            except Exception as ex: results.append({"component":e["component"],"status":"ERROR","error_type":type(ex).__name__})
    report={"project":reg["project"],"status":"REVIEW_REQUIRED","activation":False,
            "discovery":status,"candidate_count":len(plan),"candidates":[{k:e[k] for k in ("kind","component","version","filename","algorithm","digest","size")} for e in plan],"staged":results,"pending_gates":GATES,
            "download_requested":download,"note":"No installation, build, extraction, signature trust, or release approval. Git blob SHA1 is not publisher SHA256."}
    (destination/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=True)+"\n")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=pathlib.Path,required=True)
    p.add_argument("--online",action="store_true")
    p.add_argument("--download",action="store_true")
    p.add_argument("--weekly",action="store_true")
    a=p.parse_args()
    if not a.online: p.error("explicit --online is required")
    report=run(m.ROOT,a.output,a.weekly,a.download)
    print(json.dumps(report,indent=2))
    rows = report["discovery"] + report["staged"]
    counts = {key: sum(row["status"] == key for row in rows)
              for key in ("ERROR", "BLOCKED_SIZE", "DEFERRED_BUDGET")}
    print("REVIEW_REQUIRED (no activation): " + json.dumps(counts), file=sys.stderr)
    return 2  # Even fully staged artifacts require independent review.

if __name__=="__main__": sys.exit(main())
