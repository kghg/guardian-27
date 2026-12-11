"""Rev O: merge official public adult lists (StevenBlack porn-only, HaGeZi NSFW) and HaGeZi DoH/VPN/proxy bypass list
into a delta layer on top of the existing candidate corpus. Offline: inputs are pinned by SHA-256 (download separately).
Outputs: policy/domain_public/{adult_public.txt,bypass.txt,provenance.json} and grouped DNR rulesets in extension/.
Usage: python tools/build_public_domain_lists.py <dir with sb-porn-only.hosts hagezi-nsfw.txt hagezi-bypass.txt> [--allow allow.txt]"""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from domain_expansion import valid_domain, load_domains
from tools.stage_domain_corpus import PROTECTED
SOURCES = {
 "sb-porn-only.hosts": {"url": "https://raw.githubusercontent.com/StevenBlack/hosts/eb148e08206b672f572f5c3f5c1ea014e2987707/alternates/porn-only/hosts", "license": "MIT (StevenBlack/hosts)", "role": "adult"},
 "hagezi-nsfw.txt": {"url": "https://raw.githubusercontent.com/hagezi/dns-blocklists/f926561c795a9f3daa5ea5e4db202a1ea2840c68/wildcard/nsfw-onlydomains.txt", "license": "GPL-3.0 (hagezi/dns-blocklists)", "role": "adult"},
 "hagezi-bypass.txt": {"url": "https://raw.githubusercontent.com/hagezi/dns-blocklists/f926561c795a9f3daa5ea5e4db202a1ea2840c68/wildcard/doh-vpn-proxy-bypass-onlydomains.txt", "license": "GPL-3.0 (hagezi/dns-blocklists)", "role": "bypass"},
}
PER_RULE = 500
def parse(raw):
    out = set()
    for line in raw.decode("utf-8", "strict").splitlines():
        line = line.split("#", 1)[0].strip().lower()
        if not line: continue
        parts = line.split()
        if len(parts) == 2 and parts[0] in ("0.0.0.0", "127.0.0.1", "::"): line = parts[1]
        elif len(parts) != 1: continue
        d = line.rstrip(".")
        if d in ("localhost", "0.0.0.0", "local", "broadcasthost") or not valid_domain(d): continue
        out.add(d)
    return out
def covered(d, base):
    labels = d.split(".")
    return any(".".join(labels[i:]) in base for i in range(len(labels) - 1))
def minimize(names):
    """Drop names whose parent domain is already in the set (requestDomains matches subdomains)."""
    s = set(names); return sorted(d for d in s if not covered(".".join(d.split(".")[1:]), s) or d.count(".") == 0)
def protected_conflict(d, allow):
    return any(d == p or d.endswith("." + p) or p.endswith("." + d) for p in tuple(PROTECTED) + tuple(allow))
def rules(names, first_id):
    return [{"id": first_id + i, "priority": 1, "action": {"type": "block"},
             "condition": {"requestDomains": names[k:k + PER_RULE], "resourceTypes": ["main_frame", "sub_frame"]}}
            for i, k in enumerate(range(0, len(names), PER_RULE))]
def main(src, allow_path=None):
    src = Path(src); prov = {"generated_by": "tools/build_public_domain_lists.py", "sources": {}, "per_rule": PER_RULE}
    allow = [l.split("#")[0].strip() for l in Path(allow_path).read_text().splitlines() if l.split("#")[0].strip()] if allow_path else []
    sets = {}
    for f, meta in SOURCES.items():
        raw = (src / f).read_bytes(); names = parse(raw); sets[f] = names
        prov["sources"][f] = dict(meta, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), valid_names=len(names))
    base = load_domains() | {l.strip() for l in (ROOT / "domains.seed.txt").read_text().splitlines() if l.strip() and not l.startswith("#")}
    adult_all = sets["sb-porn-only.hosts"] | sets["hagezi-nsfw.txt"]
    conflicts = sorted(d for d in adult_all | sets["hagezi-bypass.txt"] if protected_conflict(d, allow))
    adult = minimize(d for d in adult_all if not covered(d, base) and d not in conflicts)
    bypass = minimize(d for d in sets["hagezi-bypass.txt"] if d not in conflicts)
    out = ROOT / "policy/domain_public"; out.mkdir(parents=True, exist_ok=True)
    for name, lst in (("adult_public.txt", adult), ("bypass.txt", bypass)):
        data = ("\n".join(lst) + "\n").encode("ascii"); (out / name).write_bytes(data)
        prov[name] = {"count": len(lst), "sha256": hashlib.sha256(data).hexdigest()}
    prov.update(excluded_protected_or_allowlisted=conflicts, allowlist=allow, union_adult=len(adult_all), already_in_existing_corpus=sum(covered(d, base) for d in adult_all),
                classification_verified=False, note="Public community lists; false positives possible. Owner can disable via config public_adult_lists_enabled / bypass_block_enabled.")
    (out / "provenance.json").write_text(json.dumps(prov, indent=1) + "\n")
    ra = rules(adult, 50000); rb = rules(bypass, 60000)
    (ROOT / "extension/adult_public_lists.json").write_text(json.dumps(ra, separators=(",", ":")) + "\n")
    (ROOT / "extension/bypass_endpoints.json").write_text(json.dumps(rb, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in prov.items() if k != "excluded_protected_or_allowlisted"}, indent=1)[:2000]); print("rules", len(ra), len(rb), "conflicts", len(conflicts))
if __name__ == "__main__":
    a = sys.argv[1:]; allow = None
    if "--allow" in a: i = a.index("--allow"); allow = a[i + 1]; del a[i:i + 2]
    main(a[0], allow)
