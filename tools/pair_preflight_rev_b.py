#!/usr/bin/env python3
"""Read-only pair preflight. No network; checks local integrity, not publisher authenticity or runtime."""
import argparse
import hashlib
import json
from pathlib import Path

SHARED = ("locked_search_data.js", "locked_search.js", "search_routes.js",
          "personal_topic.js", "search_guard.js")
VIDEO = "https://www.youtube.com/shorts/HLHFiUS-UGM"
WHEEL = "ai_edge_litert-2.4.1-cp313-cp313-manylinux_2_27_x86_64.whl"
WHEEL_DIGEST = "2cc6f0f2bb17e45c169c074d9e20a76b2c9f537ac3c865a995ef169a711d45b8"

def digest(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"not regular file: {path.name}")
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def require(ok, message):
    if not ok:
        raise ValueError(message)

def audit(g, b, originals=None):
    source, = [d for d in (b/"source").iterdir() if d.is_dir()]
    ext_g, ext_b = g/"extension", source/"Extension/Resources"
    ref_b = b/"reference/policy"
    a_g, a_b = g/"models/audio-candidate", b/"reference/audio-candidate"
    manifest_g = json.loads((a_g/"asset-manifest.json").read_text())
    manifest_b = json.loads((a_b/"asset-manifest.json").read_text())
    require(manifest_g["assets"] == manifest_b["assets"], "audio asset records diverged")
    require(len(manifest_g["assets"]) == 10 and len({x["name"] for x in manifest_g["assets"]}) == 10, "audio count")
    for entry in manifest_g["assets"]:
        name, size, expected = entry["name"], entry["bytes"], entry["sha256"]
        require(Path(name).name == name, "asset path")
        for folder in (a_g, a_b):
            path = folder/name
            require(path.stat().st_size == size and digest(path) == expected, f"audio mismatch: {name}")
        if originals:
            candidate = originals/name
            if not candidate.exists():
                candidate = originals/(Path(name).stem+"(1)"+Path(name).suffix)
            require(candidate.stat().st_size == size and digest(candidate) == expected, f"original mismatch: {name}")
    require(digest(a_g/WHEEL) == digest(a_b/WHEEL) == WHEEL_DIGEST, "LiteRT digest")
    for name in SHARED:
        require(digest(ext_g/name) == digest(ext_b/name) == digest(ref_b/name), f"shared policy mismatch: {name}")
    for ext in (ext_g, ext_b):
        manifest = json.loads((ext/"manifest.json").read_text())
        scripts = [s for s in manifest["content_scripts"] if set(SHARED).issubset(s.get("js", []))]
        require(any(s.get("all_frames") and s.get("run_at") == "document_start" for s in scripts), "shared content-script registration")
        data = json.loads((ext/"locked_search_data.js").read_text().split("const GuardianLockedData = ",1)[1].split(";\n/* Lazy lossless Unicode tables */",1)[0])
        require(VIDEO in json.dumps(data) and data["record_count"] == 2348 and len(data["terms"]) == 919, "fixed redirect or bank changed")
    dnr = json.loads((ext_g/"manifest.json").read_text())["declarative_net_request"]["rule_resources"]
    active = {rule["path"] for rule in dnr if rule["enabled"]}
    require({"domain_rules.json","locked_search_dnr.json","locked_search_frames.json"}.issubset(active), "locked DNR inactive")
    require("expanded_domains_candidate.json" not in active, "unaccepted expansion activated")
    main = json.loads((ext_g/"locked_search_dnr.json").read_text())
    frames = json.loads((ext_g/"locked_search_frames.json").read_text())
    require(len(main) == len(frames) == 400, "locked DNR count")
    for r, s in zip(main, frames):
        require(s["action"] == {"type":"block"} and s["condition"] == dict(r["condition"], resourceTypes=["sub_frame"]), "frame rule parity")
    print(json.dumps({"audio_assets_each":10,"originals_compared":bool(originals),
      "litert_each":"match","shared_files_three_copies":5,
      "mandatory_content_registration":"pass","locked_guardian_rules":len(main)+len(frames),
      "domain_expansion":"not activated",
      "scope":"static integrity only; not installed browser or native runtime"},indent=2))

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("guardian",type=Path);p.add_argument("basar",type=Path)
    p.add_argument("--originals",type=Path)
    args=p.parse_args()
    audit(args.guardian,args.basar,args.originals)
