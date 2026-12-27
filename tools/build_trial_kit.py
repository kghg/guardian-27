"""Build private test artifacts from a clean, reviewed Git commit. No publishing."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "guardian/"
NOTICE_FILES = {
    "LICENSE", "NOTICE", "THIRD_PARTY_LICENSES", "sbom/THIRD_PARTY_NOTICES.md",
    "sbom/sbom.cdx.json", "policy/ICU-LICENSE.txt", "policy/unicode17/LICENSE.txt",
    "policy/domain_candidate/LICENSE.user-supplied.txt", "third_party/licenses/Clefspeare13.txt",
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def tracked(revision):
    files = {}
    for entry in git("ls-tree", "-rz", revision).split(b"\0")[:-1]:
        meta, raw = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        name = raw.decode()
        check(mode in ("100644", "100755") and kind == "blob", "unsupported entry")
        check(not set(name.split("/")) & {"", ".", ".."} and "\\" not in name
              and ":" not in name and name not in files, "invalid archive path")
        files[name] = (mode, oid)
    check(NOTICE_FILES <= files.keys(), "license evidence missing")
    return files


def validate_extension(payload):
    manifest = json.loads(payload["manifest.json"])
    check(manifest["manifest_version"] == 3, "unexpected manifest")
    refs = [manifest["background"]["service_worker"], manifest["options_page"]]
    for section in manifest["content_scripts"]:
        refs.extend(section.get("js", []))
        refs.extend(section.get("css", []))
    for section in manifest["web_accessible_resources"]:
        refs.extend(section["resources"])
    for section in manifest["declarative_net_request"]["rule_resources"]:
        rules = json.loads(payload[section["path"]])
        check(isinstance(rules, list) and rules, "empty ruleset")
    check(all(payload.get(path) for path in refs), "missing extension resource")


def build(out):
    check(not git("status", "--porcelain", "--untracked-files=no"), "commit tracked changes first")
    revision = git("rev-parse", "--verify", "HEAD").decode().strip()
    files = tracked(revision)
    for script in ("check_paths.py", "check_repository.py"):
        subprocess.run([sys.executable, "-BS", "maintenance/" + script], check=True, cwd=ROOT)
    subprocess.run([sys.executable, "-BS", "maintenance/monitor.py", "--mode", "integrity",
                    "--source-only"], check=True, cwd=ROOT)
    check(not out.resolve().is_relative_to(ROOT), "choose a new directory outside the project")
    out.mkdir(mode=0o700)
    archive = out / "guardian-source-trial.tar"
    extension = out / "guardian-extension-trial.zip"
    with archive.open("xb") as handle:
        subprocess.run(["git", "-c", "tar.umask=0022", "archive", "--format=tar",
                        "--prefix=" + PREFIX, revision], cwd=ROOT, stdout=handle, check=True)
    payload = {}
    seen = set()
    with tarfile.open(archive, "r:") as source:
        for member in source:
            check(member.name.startswith(PREFIX) or member.name == "guardian", "unexpected prefix")
            name = member.name.removeprefix(PREFIX)
            if member.isdir():
                check(".." not in member.name.split("/"), "unsafe directory")
                continue
            check(member.isfile() and name in files and name not in seen, "unexpected source file")
            seen.add(name)
            mode, oid = files[name]
            check(bool(member.mode & 0o111) == (mode == "100755"), "mode mismatch")
            with source.extractfile(member) as stream:
                data = stream.read()
            # Compare Git object identity, not a release signature.
            h = hashlib.new("sha1" if len(oid) == 40 else "sha256")
            h.update(f"blob {len(data)}\0".encode())
            h.update(data)
            check(h.hexdigest() == oid, "archived bytes differ from Git")
            if name.startswith("extension/"):
                key = name.removeprefix("extension/")
            elif name in NOTICE_FILES or name.startswith("third_party/licenses/"):
                key = "guardian-notices/" + name
            else:
                continue
            check(key not in payload, "duplicate extension entry")
            payload[key] = data
    check(seen == files.keys(), "incomplete archive")
    validate_extension(payload)
    with zipfile.ZipFile(extension, "x", compression=zipfile.ZIP_STORED) as dest:
        for name in sorted(payload):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            dest.writestr(info, payload[name])
    with zipfile.ZipFile(extension) as z:
        check(z.namelist() == sorted(payload) and all(z.read(k) == v for k, v in payload.items()),
              "ZIP verification failed")
    note = out / "INTERNAL-ONLY.txt"
    note.write_text(f"Guardian test build {revision}\nDo not distribute. No release approval.\n"
                    "See docs/release-process.md in source. The repository SBOM includes external assets.\n",
                    encoding="utf8")
    rows = []
    for path in (archive, extension, note):
        with path.open("rb") as stream:
            rows.append(hashlib.file_digest(stream, "sha256").hexdigest() + "  " + path.name)
    with (out / "SHA256SUMS").open("x", encoding="ascii") as stream:
        stream.write("\n".join(rows) + "\n")
    print("Verified", len(seen), "tracked files and", len(payload), "ZIP entries at", revision)


if __name__ == "__main__":
    os.umask(0o077)
    check(sys.platform == "linux", "build on Linux")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
