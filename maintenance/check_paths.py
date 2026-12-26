"""Compare exact Git paths with reviewed classes. This does not approve hashes."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLASSES = {"critical", "generated-critical", "maintenance", "history", "asset", "documentation"}


def check(entries, lines):
    classified = {}
    for line in lines:
        kind, path = line.split("\t")
        if kind not in CLASSES or path in classified:
            raise ValueError("duplicate or unknown classification")
        classified[path] = kind
    actual = set()
    for entry in entries:
        info, path = entry.split("\t", 1)
        mode, _, stage = info.split()
        if mode not in {"100644", "100755"} or stage != "0" or path in actual:
            raise ValueError("unsupported Git entry")
        actual.add(path)
    if actual != classified.keys():
        raise ValueError("review added and removed paths with git diff --name-status")
    return len(actual)


if __name__ == "__main__":
    data = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=ROOT)
    lines = (ROOT / "maintenance/path-classes.tsv").read_text(encoding="utf-8").splitlines()
    print("Reviewed paths", check(data.decode().split("\0")[:-1], lines))
