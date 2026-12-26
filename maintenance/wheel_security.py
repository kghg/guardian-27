#!/usr/bin/env python3
"""Offline evidence collector. No import or execution of audited wheel code.
A successful RECORD check is internal consistency, not publisher authentication.
"""
import argparse, base64, csv, email, hashlib, io, json, pathlib, re, stat, zipfile
MAX_TOTAL=1024**3
MAX_FILES=20000
NATIVE=re.compile(r"\.so(?:\.|$)|\.dylib$|\.dll$|\.pyd$|\.a$|\.wasm$",re.I)
BROKEN_HASH="5f56499c1a74d2b862beb0c33b8016f99d095858455df9d21583bbbc1c15b582"
BROTLI=re.compile(r"libbrotli(?:dec|common|enc)(?:-[0-9a-f]+)?\.so\.(\d+)\.(\d+)\.(\d+)$",re.I)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def normalize(s):return re.sub(r"[-_.]+","-",s).lower()
def path_ok(n):
    return bool(n and not n.startswith("/") and "\\" not in n and ":" not in n and
                not any(x in ("",".","..") for x in n.rstrip("/").split("/")) and
                not any(ord(x)<32 for x in n))
def brotli_findings(names,digest):
    results=[]
    if digest==BROKEN_HASH:
        results.append("CVE-2026-111497: known affected Pillow reference wheel")
    for n in names:
        m=BROTLI.fullmatch(pathlib.PurePosixPath(n).name)
        if m and tuple(map(int,m.groups())) >= (1,0,3) and tuple(map(int,m.groups())) <= (1,2,0):
            # Conservative; fixed backports may keep an older filename.
            results.append("CVE-2026-111497: bundled Brotli version label requires review: "+n)
    return results
def decoder_findings(name, version):
    # Native filenames alone cannot identify statically linked Python decoders.
    lower = {"brotli": (1, 2, 1), "brotlicffi": (1, 2, 1, 0)}.get(normalize(name))
    if lower is None:
        return []
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,3}", version):
        parts = tuple(map(int, version.split(".")))
        if parts + (0,) * (4 - len(parts)) >= lower:
            return []
    return ["CVE-2026-111497: Brotli decoder version requires review"]


def wheel(path):
    if path.is_symlink() or not path.is_file():raise ValueError("invalid wheel path")
    digest=sha(path)
    with zipfile.ZipFile(path) as z:
        items=z.infolist()
        if len(items)>MAX_FILES or sum(i.file_size for i in items)>MAX_TOTAL:raise ValueError("wheel budget")
        names={}
        seen=set()
        for i in items:
            n=i.filename.rstrip("/")
            if not path_ok(i.filename) or n.casefold() in seen or stat.S_ISLNK(i.external_attr>>16):
                raise ValueError("unsafe or duplicate wheel member")
            seen.add(n.casefold())
            if not i.is_dir():names[n]=i
        metas=[n for n in names if n.endswith(".dist-info/METADATA")]
        records=[n for n in names if n.endswith(".dist-info/RECORD")]
        if len(metas)!=1 or len(records)!=1 or metas[0].rsplit("/",1)[0]!=records[0].rsplit("/",1)[0]:
            raise ValueError("wheel metadata/RECORD identity")
        if names[metas[0]].file_size>1024**2 or names[records[0]].file_size>8*1024**2:raise ValueError("metadata budget")
        meta=email.message_from_bytes(z.read(metas[0]))
        if not meta["Name"] or not meta["Version"]:raise ValueError("missing identity")
        table={}
        for row in csv.reader(io.StringIO(z.read(records[0]).decode("utf-8"))):
            if len(row)!=3 or row[0] in table:raise ValueError("invalid RECORD")
            table[row[0]]=row[1:]
        if set(table)!=set(names):raise ValueError("RECORD coverage mismatch")
        native=[]
        for n,i in names.items():
            h,size=table[n]
            if n==records[0]:
                if h or size:raise ValueError("invalid self RECORD")
                continue
            if not h.startswith("sha256=") or size!=str(i.file_size):raise ValueError("invalid RECORD hash/size")
            with z.open(i) as f:d=hashlib.file_digest(f,"sha256").digest()
            if h[7:]!=base64.urlsafe_b64encode(d).decode().rstrip("="):raise ValueError("RECORD hash mismatch: "+n)
            if NATIVE.search(n):native.append({"path":n,"sha256":d.hex(),"bytes":i.file_size})
        return {"name":meta["Name"],"version":meta["Version"],"sha256":digest,
                "record_files":len(names)-1,"requires_dist":meta.get_all("Requires-Dist",[]),
                "native":native,"findings":brotli_findings(names,digest) + decoder_findings(meta["Name"], meta["Version"])}
def scan(root):
    result={"status":"INCOMPLETE_SECURITY_REVIEW","wheels":[],"errors":[],"declarations":[]}
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not p.is_file():continue
        rel=p.relative_to(root).as_posix()
        if p.suffix==".whl":
            try:result["wheels"].append({"path":rel,**wheel(p)})
            except (ValueError,OSError,zipfile.BadZipFile,UnicodeError) as e:
                result["errors"].append({"path":rel,"error":str(e)})
        elif p.name in ("Package.resolved","Package.swift","package.json","package-lock.json","pnpm-lock.yaml","yarn.lock","project.pbxproj") or p.name.startswith("requirements") and p.suffix==".txt" or p.name in ("tf.min.js","nsfwjs.min.js"):
            result["declarations"].append({"path":rel,"sha256":sha(p)})
    return result
def reject_known_affected(lock,wheel_dir):
    # Before pip or creation of an environment. Restrict to exact hashes named by lock.
    hashes=set(re.findall(r"--hash=sha256:([a-f0-9]{64})",lock))
    if BROKEN_HASH in hashes:raise ValueError("CVE-2026-111497: affected Pillow wheel is quarantined; use a verified corrected artifact")
    for p in pathlib.Path(wheel_dir).glob("*.whl"):
        # Check selected artifacts even when renamed; unrelated quarantined wheels may remain.
        if p.is_symlink():raise ValueError("symlink wheel path")
        if sha(p) not in hashes:continue
        record=wheel(p)
        if record["findings"]:raise ValueError("; ".join(record["findings"]))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=pathlib.Path);a=p.parse_args()
    result=scan(a.root)
    print(json.dumps(result,indent=2))
    raise SystemExit(2 if result["errors"] or any(w["findings"] for w in result["wheels"]) else 0)
