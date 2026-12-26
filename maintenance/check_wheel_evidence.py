"""Offline cross-check of wheel bytes, internal records and SBOM identities."""
import json
from pathlib import Path
from wheel_security import wheel, normalize


def check(root):
    components = json.loads((root / "sbom/sbom.cdx.json").read_text())["components"]
    expected = {}
    for item in components:
        for prop in item.get("properties", []):
            if prop["name"] != "file" or not prop["value"].endswith(".whl"):
                continue
            path = prop["value"]
            if path in expected:
                raise ValueError("duplicate SBOM path")
            digest, = [h["content"] for h in item["hashes"] if h["alg"] == "SHA-256"]
            expected[path] = (normalize(item["name"]), item["version"], digest)
    paths = {p.relative_to(root).as_posix() for folder in ("models", "wheelhouse")
             for p in (root / folder).rglob("*.whl")}
    if not paths or paths != set(expected):
        raise ValueError("restore missing wheels or review unlisted artifacts")
    for path in sorted(paths):
        data = wheel(root / path)
        actual = normalize(data["name"]), data["version"], data["sha256"]
        if actual != expected[path] or data["findings"]:
            raise ValueError("wheel evidence mismatch or unresolved finding")
    return len(paths)


if __name__ == "__main__":
    print("Wheel evidence records checked", check(Path(__file__).resolve().parents[1]))
