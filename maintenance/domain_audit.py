"""Offline domain corpus structural audit; no DNS or site visits, no activation."""
import argparse, ctypes, ctypes.util, hashlib, json, pathlib, re
EXPECTED="7f860e63970a49e7e38f3814d681da3bb4906e2fb541276004e48daf49d46927"
COUNT=216853
LABEL=re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z")
PROTECTED=("youtube.com","youtu.be","google.com","google.co.il","google.co.uk","google.de","google.fr","bing.com","duckduckgo.com","apple.com","microsoft.com","github.com","wikipedia.org","reddit.com","x.com","twitter.com","openai.com","pypi.org","mozilla.org","search.brave.com","search.yahoo.com")
def audit(corpus,rules,extra=None):
    raw=corpus.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED:raise ValueError("corpus hash")
    entries=raw.decode("ascii").splitlines()
    if len(entries)!=COUNT or entries!=sorted(set(entries)):raise ValueError("corpus count/order")
    if any(len(x)>253 or "." not in x or any(not LABEL.fullmatch(y) for y in x.split(".")) for x in entries):raise ValueError("domain syntax")
    data=json.loads(rules.read_text())
    flattened=[]
    ids=set()
    if type(data) is not list or len(data)!=434:raise ValueError("DNR group count")
    for index,row in enumerate(data):
        if (type(row) is not dict or set(row)!={"id","priority","action","condition"}
                or type(row["id"]) is not int or row["id"]!=40000+index
                or type(row["priority"]) is not int or row["priority"]!=1
                or row["id"] in ids or row["action"]!={"type":"block"}):raise ValueError("DNR contract")
        condition=row["condition"]
        if (type(condition) is not dict or set(condition)!={"requestDomains","resourceTypes"}
                or condition["resourceTypes"]!=["main_frame","sub_frame"]
                or type(condition["requestDomains"]) is not list
                or not 1<=len(condition["requestDomains"])<=500):raise ValueError("DNR coverage contract")
        ids.add(row["id"])
        flattened.extend(row["condition"]["requestDomains"])
    if flattened!=entries:raise ValueError("DNR corpus divergence")
    if extra and extra.read_bytes()!=raw:raise ValueError("runtime corpus divergence")
    names=set(entries)
    matches=[host for host in PROTECTED if any(name==host or name.endswith("."+host) or host.endswith("."+name) for name in names)]
    psl_status="NOT_RUN";suffix_count=None;psl_revision=None
    lib=ctypes.util.find_library("psl")
    if lib:
        psl=ctypes.CDLL(lib);psl.psl_builtin.restype=ctypes.c_void_p
        psl.psl_is_public_suffix2.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_int]
        psl.psl_is_public_suffix2.restype=ctypes.c_int
        psl.psl_builtin_sha1sum.restype=ctypes.c_char_p
        context=psl.psl_builtin()
        if context:
            suffix_count=sum(bool(psl.psl_is_public_suffix2(context,x.encode(),3)) for x in entries)
            psl_status="PASS" if suffix_count==0 else "FAIL"
            value=psl.psl_builtin_sha1sum()
            psl_revision=value.decode() if value else None
    return {"count":len(entries),"sha256":EXPECTED,"rules":len(data),"exact_rule_parity":True,
            "protected_sample_count":len(PROTECTED),"protected_sample_matches":matches,
            "public_suffix_check":psl_status,"public_suffix_matches":suffix_count,"libpsl_builtin_sha1":psl_revision,
            "release":"BLOCKED_PENDING_UPSTREAM_REVISION_CLASSIFICATION_AND_BROWSER_ACCEPTANCE",
            "scope":"structural only; no proof of per-domain category accuracy or installed-browser activation"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("corpus",type=pathlib.Path);p.add_argument("rules",type=pathlib.Path);p.add_argument("--extra",type=pathlib.Path)
    a=p.parse_args();print(json.dumps(audit(a.corpus,a.rules,a.extra),indent=2))
