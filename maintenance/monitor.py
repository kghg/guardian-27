#!/usr/bin/env python3
"""Development-only, read-only upstream monitoring. No runtime imports or activation."""
import argparse, concurrent.futures, datetime, hashlib, json, pathlib, re, ssl, sys
import urllib.request, urllib.parse, urllib.error

ROOT = pathlib.Path(__file__).resolve().parents[1]
HOSTS = {"pypi.org", "registry.npmjs.org", "api.github.com", "huggingface.co",
         "www.unicode.org", "api.osv.dev", "nodejs.org"}
LIMIT = 8 * 1024 * 1024
TIMEOUT = 12
SHA = re.compile(r"^[a-f0-9]{64}$")
ID = re.compile(r"^[A-Za-z0-9_.:/@+\-]{1,180}$")

def package_key(ecosystem, name):
    return (ecosystem,re.sub(r"[-_.]+","-",name).lower() if ecosystem=="PyPI" else name)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("redirect not allowed in metadata monitor")

def request(url, payload=None):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.hostname not in HOSTS or u.username or u.password or u.port not in (None,443):
        raise ValueError("unapproved endpoint")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    body = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, headers={
        "User-Agent":"local-filter-development-monitor/1", "Accept":"application/json",
        "Content-Type":"application/json"})
    with opener.open(req, timeout=TIMEOUT) as r:
        if r.status != 200: raise ValueError("unexpected HTTP status")
        if r.headers.get("Content-Length") and int(r.headers["Content-Length"]) > LIMIT:
            raise ValueError("response exceeds budget")
        data = r.read(LIMIT+1)
    if len(data)>LIMIT: raise ValueError("response exceeds budget")
    return data

def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate metadata key")
        result[key] = value
    return result

def _bad_constant(value):
    raise ValueError("non-standard metadata number")

def api(url, payload=None):
    return json.loads(request(url,payload), object_pairs_hook=_unique_object,
                      parse_constant=_bad_constant)

def safe_id(x):
    if not isinstance(x,str) or not ID.fullmatch(x):
        raise ValueError("invalid upstream identifier")
    return x

def digest_file(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda:f.read(1024*1024),b""): h.update(part)
    return h.hexdigest()

def safe_local(root, rel):
    p=pathlib.PurePosixPath(rel)
    if p.is_absolute() or ".." in p.parts or "\\" in rel or not p.parts:
        raise ValueError("unsafe path")
    cur=root
    for part in p.parts:
        cur=cur/part
        if cur.is_symlink(): raise ValueError("symlink not accepted")
    return cur

def verify_integrity(root, inventory):
    missing, changed, errors=[],[],[]
    for rel,expected in sorted(inventory.items()):
        if not SHA.fullmatch(expected): raise ValueError("invalid hash")
        try:
            p=safe_local(root,rel)
            if not p.is_file(): missing.append(rel)
            elif digest_file(p)!=expected: changed.append(rel)
        except (ValueError,OSError):
            errors.append(rel)
    return {"status":"PASS" if not (missing or changed or errors) else "FAIL",
            "checked":len(inventory),"missing":missing,"changed":changed,"errors":errors}

def version_candidates(registry, root):
    """Use live declared exact pins; range/unresolved entries never get a clean scan."""
    found={}
    for entry in registry["packages"]:
        found[package_key(entry["ecosystem"],entry["name"])]=dict(entry)
    for rel in registry.get("requirement_files",[]):
        p=safe_local(root,rel)
        if not p.is_file():
            raise ValueError("declared requirements missing: "+rel)
        for line in p.read_text(encoding="utf-8").splitlines():
            line=line.split("#",1)[0].strip()
            if not line or line.startswith("-r "): continue
            m=re.fullmatch(r"([A-Za-z0-9_.-]+)(.*)",line)
            if not m: raise ValueError("unparsed requirement")
            name, spec=m.groups()
            key=package_key("PyPI",name)
            pin=re.fullmatch(r"==([A-Za-z0-9_.+-]+)",spec)
            old=found.get(key,{})
            val={"ecosystem":"PyPI","name":name,"version":pin[1] if pin else None,
                 "declared":spec,"source":"requirements"}
            if old.get("source")=="requirements" and old.get("version")!=val["version"]:
                raise ValueError("conflicting requirements: "+name)
            found[key]=val
    return sorted(found.values(),key=lambda e:(e["ecosystem"],e["name"].lower()))

def latest(pkg, query=api):
    name=safe_id(pkg["name"])
    if pkg["ecosystem"]=="PyPI":
        data=query("https://pypi.org/pypi/"+urllib.parse.quote(name,safe="")+"/json")
        value=safe_id(data["info"]["version"])
    elif pkg["ecosystem"]=="npm":
        data=query("https://registry.npmjs.org/"+urllib.parse.quote(name,safe="")+"/latest")
        value=safe_id(data["version"])
    else: raise ValueError("unsupported package ecosystem")
    current=pkg.get("version")
    return {"name":name,"ecosystem":pkg["ecosystem"],"current":current,"latest":value,
            "status":"UNRESOLVED_PIN" if current is None else ("SAME_REPORTED_VERSION" if current==value else "REVIEW_VERSION_DIFFERENCE")}

def advisories(packages, query=api):
    exact=[p for p in packages if p.get("version")]
    result=[]
    for offset in range(0,len(exact),50):
        batch=exact[offset:offset+50]
        payload={"queries":[{"package":{"name":safe_id(p["name"]),"ecosystem":safe_id(p["ecosystem"])},
                            "version":safe_id(p["version"])} for p in batch]}
        data=query("https://api.osv.dev/v1/querybatch",payload)
        rows=data["results"]
        if not isinstance(rows,list) or len(rows)!=len(batch): raise ValueError("incomplete OSV results")
        for p,row in zip(batch,rows):
            if not isinstance(row,dict) or not set(row).issubset({"vulns","next_page_token"}):
                raise ValueError("unexpected OSV result")
            if "next_page_token" in row and (
                    not isinstance(row["next_page_token"],str)
                    or not row["next_page_token"]
                    or len(row["next_page_token"])>4096):
                raise ValueError("invalid OSV continuation")
            vulns=row.get("vulns",[])
            if not isinstance(vulns,list) or any(not isinstance(v,dict) or "id" not in v for v in vulns):
                raise ValueError("invalid vulnerability list")
            ids=sorted({safe_id(v["id"]) for v in vulns})
            result.append({"name":p["name"],"ecosystem":p["ecosystem"],"version":p["version"],
                           "advisories":ids,"status":"INCOMPLETE" if row.get("next_page_token") else
                           ("ADVISORY_FOUND" if ids else "NO_KNOWN_ADVISORY_RETURNED")})
    return result

def pypi_release_advisory(pkg, query=api):
    """Exact-release PyPI advisory metadata, independent endpoint from OSV.
    Databases may share underlying feeds; no advisory does not prove safety.
    """
    name=safe_id(pkg["name"])
    version=pkg.get("version")
    if pkg["ecosystem"]!="PyPI" or not version:
        return {"name":name,"status":"UNRESOLVED_OR_UNSUPPORTED"}
    version=safe_id(version)
    data=query("https://pypi.org/pypi/"+urllib.parse.quote(name,safe="")+"/"+urllib.parse.quote(version,safe="")+"/json")
    info=data["info"]
    if package_key("PyPI",info["name"])!=package_key("PyPI",name) or info["version"]!=version:
        raise ValueError("release identity mismatch")
    rows=data["vulnerabilities"]
    if not isinstance(rows,list):raise ValueError("invalid vulnerability list")
    active=[];withdrawn=[]
    for row in rows:
        if not isinstance(row,dict) or (row.get("withdrawn") is not None and not isinstance(row.get("withdrawn"),str)) or "withdrawn" not in row:raise ValueError("invalid advisory record")
        if row["withdrawn"] is not None:
            try:datetime.datetime.fromisoformat(row["withdrawn"].replace("Z","+00:00"))
            except ValueError:raise ValueError("invalid withdrawal timestamp")
        (withdrawn if row["withdrawn"] is not None else active).append(safe_id(row["id"]))
    return {"name":name,"version":version,"source":"PyPI release JSON",
            "advisories":sorted(set(active)),"withdrawn":sorted(set(withdrawn)),
            "status":"ADVISORY_FOUND" if active else "NO_KNOWN_ADVISORY_RETURNED"}

def source_metadata(s, query=api, read=request):
    kind=s["kind"]
    if kind=="hf":
        data=query("https://huggingface.co/api/models/"+safe_id(s["repo"])+"?blobs=true")
        sha=safe_id(data["sha"])
        siblings=data["siblings"]
        if not isinstance(siblings,list):
            raise ValueError("invalid model asset inventory")
        files={}
        for item in siblings:
            if not isinstance(item,dict) or not isinstance(item.get("rfilename"),str):
                raise ValueError("invalid model asset record")
            name=item["rfilename"]
            if name in files:
                raise ValueError("duplicate model asset record")
            files[name]=item
        observed=[]
        for asset in s.get("assets",[]):
            item=files.get(asset["name"],{})
            digest=item.get("lfs",{}).get("sha256")
            if digest is not None and not SHA.fullmatch(digest): raise ValueError("invalid LFS hash")
            observed.append({"name":asset["name"],"local_sha256":asset["sha256"],
                "upstream_sha256":digest,"status":"MATCH" if digest==asset["sha256"] else
                ("REVIEW_CHANGE" if digest else "UPSTREAM_HASH_UNAVAILABLE")})
        return {"revision":sha,"assets":observed,"status":"METADATA_ONLY_REVIEW"}
    if kind=="github_release":
        data=query("https://api.github.com/repos/"+safe_id(s["repo"])+"/releases/latest")
        value=safe_id(data["tag_name"])
        return {"latest_tag":value,"baseline":s.get("version"),"status":"METADATA_ONLY_REVIEW"}
    if kind=="github_commit":
        q=urllib.parse.urlencode({"path":s["path"],"per_page":1})
        data=query("https://api.github.com/repos/"+safe_id(s["repo"])+"/commits?"+q)
        if not data: raise ValueError("no source commits")
        return {"revision":safe_id(data[0]["sha"]),"status":"METADATA_ONLY_REVIEW"}
    if kind=="unicode":
        raw=read("https://www.unicode.org/Public/UCD/latest/ReadMe.txt")
        text=raw.decode("utf-8")
        # Official metadata is not itself a verified data archive.
        versions=sorted(set(re.findall(r"(?<![\d.])\d{1,2}\.\d{1,2}\.\d{1,2}(?![\d.])",text)))
        return {"observed_versions":versions,"readme_sha256":hashlib.sha256(raw).hexdigest(),
                "baseline":s.get("version"),"status":"METADATA_ONLY_REVIEW"}
    if kind=="manual":
        return {"status":"MANUAL_REQUIRED","reason":s["reason"]}
    raise ValueError("unsupported source type")

def review_reasons(result):
    """Bounded diagnostics for logs. Keep the full evidence in the JSON report."""
    counts = {}
    def count(key, n=1):
        if n:
            counts[key] = counts.get(key, 0) + n
    if result["native_review"]["status"] != "COMPLETE":
        count("native_incomplete")
    count("native_blockers", len(result["native_review"]["known_blockers"]))
    count("collection_errors", len(result["errors"]))
    wheels = result.get("wheel_security", {})
    if wheels.get("status") != "COMPLETE":
        count("wheel_review_incomplete")
    count("wheel_errors", len(wheels.get("errors", [])))
    for wheel in wheels.get("wheels", []):
        count("wheel_findings", len(wheel["findings"]))
    for group, clean in (("packages", "SAME_REPORTED_VERSION"),
                         ("advisories", "NO_KNOWN_ADVISORY_RETURNED"),
                         ("pypi_advisories", "NO_KNOWN_ADVISORY_RETURNED"),
                         ("sources", "MATCH")):
        for row in result[group]:
            if row["status"] != clean:
                count(group + "." + row["status"])
    return counts


def log_review_details(report, stream):
    """Identify affected pins without printing arbitrary remote messages."""
    for source in ("advisories", "pypi_advisories"):
        for row in report[source]:
            if row["status"] != "ADVISORY_FOUND":
                continue
            ids = row["advisories"]
            print("Affected pin:", source, safe_id(row["name"]), safe_id(row["version"]),
                  len(ids), [safe_id(value) for value in ids[:10]], file=stream)
    for row in report["packages"]:
        if row["status"] in ("UNRESOLVED_PIN", "REVIEW_VERSION_DIFFERENCE"):
            print("Version review:", row["status"], safe_id(row["name"]),
                  row["current"], safe_id(row["latest"]), file=stream)


def scan(registry,root,weekly=False):
    packages=version_candidates(registry,root)
    result={"project":registry["project"],"utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "scope":"PUBLIC_METADATA_ONLY; no installation, deployment or runtime changes",
            "coverage":"PARTIAL; no complete platform lock/SBOM/native binary audit yet",
            "packages":[],"advisories":[],"pypi_advisories":[],"sources":[],"errors":[]}
    def get(p):
        try: return latest(p)
        except Exception as exc: return {"name":p["name"],"status":"ERROR","error_type":type(exc).__name__}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        result["packages"]=list(pool.map(get,packages))
    try: result["advisories"]=advisories(packages)
    except Exception as exc: result["errors"].append({"task":"OSV","error_type":type(exc).__name__})
    def pypi_get(p):
        try:return pypi_release_advisory(p)
        except Exception as exc:return {"name":p["name"],"status":"ERROR","error_type":type(exc).__name__}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        result["pypi_advisories"]=list(pool.map(pypi_get,[p for p in packages if p["ecosystem"]=="PyPI"]))
    if weekly:
        def get_source(s):
            try: return {"id":s["id"],**source_metadata(s)}
            except Exception as exc: return {"id":s["id"],"status":"ERROR","error_type":type(exc).__name__}
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            result["sources"]=list(pool.map(get_source,registry["sources"]))
    # Package metadata APIs cannot account for embedded libraries. Preserve known
    # historical native blockers until a reviewed artifact-specific resolution exists.
    result["native_review"]={"status":"INCOMPLETE","known_blockers":[]}
    findings=root/"maintenance/rev-d-findings.json"
    try:
        native=json.loads(findings.read_text(encoding="utf-8"))
        pillow=native["pillow"]
        advisory=safe_id(pillow["known_remaining_native_advisory"])
        if not SHA.fullmatch(pillow["sha256"]):
            raise ValueError("invalid historical wheel digest")
        result["native_review"]["known_blockers"].append({"component":"Pillow bundled Brotli (historical wheel)",
            "sha256":pillow["sha256"], "artifact_match":"UNKNOWN",
            "advisory":advisory,"status":"HISTORICAL_OPEN_REQUIRES_ARTIFACT_REVIEW"})
    except (OSError,KeyError,ValueError,TypeError):
        result["errors"].append({"task":"native_blocker_inventory","error_type":"MissingOrInvalid"})
    # Record exact native artifact consistency and quarantine status independently of network responses.
    try:
        from wheel_security import scan as wheel_scan
        result["wheel_security"]=wheel_scan(root)
        wheels = result["wheel_security"]
        for blocker in result["native_review"]["known_blockers"]:
            if any(w["sha256"] == blocker["sha256"] for w in wheels["wheels"]):
                blocker["artifact_match"] = "PRESENT"
            elif not wheels["errors"]:
                blocker["artifact_match"] = "NOT_IN_SCANNED_WHEELS"
    except Exception as exc:
        result["errors"].append({"task":"wheel_security","error_type":type(exc).__name__})
    result["review_reasons"] = review_reasons(result)
    result["attention_required"] = bool(result["review_reasons"])
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=pathlib.Path,default=ROOT)
    p.add_argument("--mode",choices=["inventory","integrity","daily","weekly"],default="inventory")
    p.add_argument("--online",action="store_true",help="Explicitly permit public metadata queries")
    p.add_argument("--source-only",action="store_true",help="Integrity mode: skip models/ and wheelhouse/ (binary assets are governed by their own manifests)")
    args=p.parse_args()
    root=args.root.resolve()
    registry=json.loads((ROOT/"maintenance/registry.json").read_text())
    if args.mode=="integrity":
        inv=json.loads((ROOT/"maintenance/rev-n-integrity.json").read_text())
        if args.source_only:
            inv={k:v for k,v in inv.items() if not k.startswith(("models/","wheelhouse/"))}
        result=verify_integrity(root,inv)
        result["scope"]="source-only" if args.source_only else "full-tree"
        code=0 if result["status"]=="PASS" else 2
    elif args.mode=="inventory":
        result={"project":registry["project"],"packages":version_candidates(registry,root),
                "sources":registry["sources"],"coverage":"inventory only"}
        code=0
    else:
        if not args.online: p.error("online scan requires --online; no implicit network")
        result=scan(registry,root,args.mode=="weekly")
        code=2 if result["attention_required"] else 0
        if code:
            print("Review blockers: " + json.dumps(result["review_reasons"], sort_keys=True), file=sys.stderr)
            log_review_details(result, sys.stderr)
            for item in result["native_review"]["known_blockers"]:
                print("Historical wheel:", item["advisory"], item["artifact_match"], file=sys.stderr)
            for item in result["errors"]:
                print("Collection error:", item["task"], item["error_type"], file=sys.stderr)
    print(json.dumps(result,ensure_ascii=True,indent=2))
    return code
if __name__=="__main__":
    sys.exit(main())
