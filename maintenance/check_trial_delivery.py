"""Offline internal delivery rehearsal. Never grant release approval."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
KIT = {"guardian-source-trial.tar", "guardian-extension-trial.zip", "INTERNAL-ONLY.txt", "SHA256SUMS"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(base, name):
    path = base / name
    require(path.is_file() and not path.is_symlink() and path.resolve() == base.resolve() / name,
            "missing, linked or non-regular delivery file")
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def restored(root, script, components):
    """Check the current restoration recipe as data. Do not run the downloader."""
    require(re.findall(r'^TAG=.*$', script, re.M) == ['TAG="v27-rev-n"'], "unexpected asset tag")
    require(re.findall(r'^REPO=.*$', script, re.M) == ['REPO="kghg/guardian-27"'], "unexpected repository")
    recipe = {}
    for line in script.splitlines():
        if not re.match(r"^\s*fetch\b", line) or line.startswith("fetch() {"):
            continue
        match = re.fullmatch(r'fetch "([a-zA-Z0-9_./-]+)" "([a-zA-Z0-9_.-]+)" "([0-9a-f]{64})"', line)
        require(match, "unrecognized restore entry")
        name, asset, expected = match.groups()
        require(name.startswith(("models/", "wheelhouse/")) and
                not set(name.split("/")) & {"", ".", ".."} and asset == Path(name).name and
                name not in recipe, "invalid or duplicate restore target")
        recipe[name] = expected
    require(len(recipe) == len({Path(n).name for n in recipe}) == 5, "review asset inventory")
    evidence = {}
    for component in components:
        props = component.get("properties", [])
        delivery = [p["value"] for p in props if p["name"] == "delivery"]
        if not delivery or delivery == ["git"]:
            continue
        require(delivery == ["v27-rev-n release asset"], "review delivery type")
        name, = [p["value"] for p in props if p["name"] == "file"]
        sha, = [h["content"] for h in component["hashes"] if h["alg"] == "SHA-256"]
        require(name not in evidence, "duplicate asset in SBOM")
        evidence[name] = sha
    require(evidence == recipe, "restoration recipe differs from SBOM")
    for name, sha in evidence.items():
        require(digest(root, name) == sha, "restored asset bytes differ")


def compare(candidate, rebuilt):
    for directory in (candidate, rebuilt):
        require(directory.is_dir() and not directory.is_symlink() and
                {p.name for p in directory.iterdir()} == KIT, "unexpected trial directory")
    for name in sorted(KIT):
        require(digest(candidate, name) == digest(rebuilt, name), "trial differs from rebuild")


def main(candidate):
    def run(*args):
        subprocess.run([sys.executable, "-BS", *args], check=True, cwd=ROOT)

    restored(ROOT, (ROOT / "tools/fetch_large_files.sh").read_text(),
             json.loads((ROOT / "sbom/sbom.cdx.json").read_text())["components"])
    print("Five restored assets matched the recipe and SBOM", flush=True)
    run("tools/check_locked_policy.py")
    run("maintenance/monitor.py", "--mode", "integrity")
    run("maintenance/check_wheel_evidence.py")
    with tempfile.TemporaryDirectory() as temp:
        rebuilt = Path(temp) / "rebuild"
        run("tools/build_trial_kit.py", str(rebuilt))
        compare(candidate, rebuilt)
    print("Trial matches clean rebuild. Distribution remains on hold.")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    main(parser.parse_args().candidate)
