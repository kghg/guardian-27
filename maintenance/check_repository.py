"""Offline, tracked-tree review. Never print matched text."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SECRET = re.compile(
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[a-zA-Z0-9]{36,}"
    rb"|github_pat_[a-zA-Z0-9_]{55,}|AKIA[0-9A-Z]{16}|sk-[a-zA-Z0-9_-]{38,}"
)


def check():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    paths = {ROOT / name for name in tracked.decode().split("\0") if name}
    links = 0
    for path in sorted(paths):
        data = path.read_bytes()
        if b"\0" not in data and SECRET.search(data):
            raise ValueError("Potential credential in tracked text. Review privately.")
        if path.suffix != ".md":
            continue
        for url in re.findall(r"\]\(([^\s)]+)\)", data.decode("utf8")):
            target = urlsplit(url.strip("<>"))
            if target.scheme or target.netloc or not target.path:
                continue
            dest = (path.parent / unquote(target.path)).resolve()
            if dest not in paths and not (dest.is_relative_to(ROOT) and dest.is_dir()):
                raise ValueError("Unresolved Markdown target in " + path.relative_to(ROOT).as_posix())
            links += 1
    print("Local Markdown path checks", links)
    for name in ("LICENSE", "NOTICE", "THIRD_PARTY_LICENSES", "sbom/THIRD_PARTY_NOTICES.md"):
        if not (ROOT / name).read_text().strip():
            raise ValueError("Missing license evidence")
    bom = json.loads((ROOT / "sbom/sbom.cdx.json").read_text())
    if bom["metadata"]["component"]["licenses"] != [{"license": {"id": "AGPL-3.0-only"}}]:
        raise ValueError("First-party license mismatch")
    checked = 0
    for component in bom["components"]:
        props = {p["name"]: p["value"] for p in component.get("properties", [])}
        if props.get("delivery") != "git":
            continue
        path = ROOT / props["file"]
        digest, = [h["content"] for h in component["hashes"] if h["alg"] == "SHA-256"]
        if path not in paths or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Tracked SBOM component mismatch")
        checked += 1
    if not checked:
        raise ValueError("Empty tracked SBOM")
    print("Tracked SBOM identities", checked)


if __name__ == "__main__":
    check()
