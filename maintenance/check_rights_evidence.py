"""Read-only attribution evidence. No network, domain output or candidate activation."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import domain_public
from tools.build_public_domain_lists import (
    SOURCES, covered, load_domains, minimize, parse, protected_conflict, rules,
)

LAYERS = {
    "bigdargon": "a5da81145c41edc7783ac3057a57b892b43afca453504ac5a140747d52c2001b",
    "brijrajparmar27": "cf62eb5440dd85799b410303fe50df6eaf75c499f5605756420707088d56ce9a",
    "clefspeare13": "0af2d8d380778600b3865131eaf1d88f94479e96afabb0ff4d5537afb7923ca1",
    "sinfonietta": "d017cacf564e80382c5bc659b7998f4bc07c32bfa0d0a1d084f99292529203a4",
    "sinfonietta-snuff": "b3a520a880082714add887c81b57810e8668238c4fec689c1a79b7f2cf511de8",
    "tiuxo": "2e30d7012de8560ced54c92963a1fc9e8b755c437d691d20fa268e810897399c",
}
EARLY = "8fd093c5a91396d6c0afa16e7403d073dedbac165129aa32bbd1fc7a28ec8e0b"
NOTICE = "57558ab63f1416709397f695540eb21854fdd10e55e7fce3a8b85554265c7a76"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify(path, digest):
    check(path.is_file() and not path.is_symlink(), "missing or linked input")
    with path.open("rb") as stream:
        check(hashlib.file_digest(stream, "sha256").hexdigest() == digest, "digest mismatch")


def names(path, digest):
    check(path.is_file() and not path.is_symlink() and path.stat().st_size <= 4_000_000,
          "invalid list input")
    data = path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == digest, "input hash mismatch")
    return parse(data)


def models():
    components = json.loads((ROOT / "sbom/sbom.cdx.json").read_bytes())["components"]
    paths = set()
    for item in components:
        if item["type"] != "machine-learning-model":
            continue
        filename, = [p["value"] for p in item["properties"] if p["name"] == "file"]
        path = ROOT / filename
        check(path.resolve().is_relative_to(ROOT / "models") and path not in paths
              and item.get("licenses"), "invalid model identity")
        digest, = [h["content"] for h in item["hashes"] if h["alg"] == "SHA-256"]
        verify(path, digest)
        paths.add(path)
    check(len(paths) == 12, "review model coverage")
    wheel, = (ROOT / "wheelhouse").glob("nudenet-*.whl")
    with zipfile.ZipFile(wheel) as z:
        for suffix in ("LICENSE", "LICENSE.md"):
            check(b"GNU AFFERO GENERAL PUBLIC LICENSE" in z.read("nudenet-3.4.2.dist-info/" + suffix),
                  "review NudeNet license")
        with z.open("nudenet/320n.onnx") as f:
            embedded = hashlib.file_digest(f, "sha256").hexdigest()
    for subdir in ("visual", "visual-dual", "visual-s2"):
        verify(ROOT / "models" / subdir / "320n.onnx", embedded)
    print("SBOM model records", len(paths), "NudeNet copies including wheel", 4)


def compare(source):
    verify(ROOT / "third_party/licenses/Clefspeare13.txt", NOTICE)
    ledger = json.loads((domain_public.ROOT / "provenance.json").read_bytes())
    inputs = {key: names(source / key, ledger["sources"][key]["sha256"]) for key in SOURCES}
    layers = {key: names(source / key, h) for key, h in LAYERS.items()}
    early = names(source / "oct6", EARLY)
    retained = layers.pop("clefspeare13")
    check(retained <= early, "unexplained later additions")
    print("earlier, retained, absent", len(early), len(retained), len(early - retained))
    sb = inputs["sb-porn-only.hosts"]
    other = set.union(*layers.values())
    union = other | retained
    print("aggregate-only, layer-only", len(sb - union), len(union - sb))
    base = load_domains() | {s.strip() for s in (ROOT / "domains.seed.txt").read_text().splitlines()
                             if s.strip() and not s.startswith("#")}
    allow = [line.partition("#")[0].strip() for line in
             (domain_public.ROOT / "allow.txt").read_text().splitlines()]
    allow = [entry for entry in allow if entry]
    check(allow == ledger["allowlist"], "review exclusions")
    bypass = minimize(d for d in inputs["hagezi-bypass.txt"] if not protected_conflict(d, allow))
    check(set(bypass) == domain_public.load("bypass.txt"), "bypass mismatch")
    check(rules(bypass, 60000) == json.loads((ROOT / "extension/bypass_endpoints.json").read_bytes()),
          "bypass DNR mismatch")

    def build(layer):
        return minimize(d for d in layer | inputs["hagezi-nsfw.txt"]
                        if not covered(d, base) and not protected_conflict(d, allow))

    original = build(sb)
    existing = set(original)
    check(len(existing) == len(original), "duplicate entry")
    check(existing == domain_public.load("adult_public.txt"), "adult mismatch")
    check(rules(original, 50000) == json.loads((ROOT / "extension/adult_public_lists.json").read_bytes()),
          "adult DNR mismatch")
    print("baseline entries, rules", len(existing), len(rules(original, 50000)))
    # Preserve only names with independent layer evidence and aggregate membership.
    for label, layer in (("without one layer", other & sb), ("without aggregate", set())):
        result = build(layer)
        candidate = set(result)
        lost = sum(not covered(d, candidate) for d in existing)
        gained = sum(not covered(d, existing) for d in candidate)
        check(not gained, "candidate expands blocking")
        print("removed and newly explicit entries", len(existing - candidate), len(candidate - existing))
        print(label, "entries, rules, lost suffixes, new coverage",
              len(result), len(rules(result, 50000)), lost, gained)


if __name__ == "__main__":
    models()
    compare(Path(sys.argv[1]))
