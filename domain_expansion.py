"""Local opt-in domain corpus; exact label suffix, no network or raw URL logging."""
from pathlib import Path
from hashlib import sha256
import re
LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z")

def valid_domain(name):
    return 0 < len(name) <= 253 and "." in name and all(LABEL.fullmatch(x) for x in name.split("."))
from bounded_file import read
EXPECTED = "7f860e63970a49e7e38f3814d681da3bb4906e2fb541276004e48daf49d46927"
COUNT = 216853
ROOT = Path(__file__).resolve().parent / "policy/domain_candidate/domains.txt"

_validated = None

def load_domains(path=ROOT):
    global _validated
    raw = read(path, 8*1024*1024)
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("domain corpus integrity")
    if _validated is not None:
        return _validated
    if not raw.endswith(b"\n"):
        raise ValueError("domain corpus framing")
    names = raw[:-1].decode("ascii").split("\n")
    if len(names) != COUNT:
        raise ValueError("domain corpus count")
    for i, name in enumerate(names):
        if not valid_domain(name) or (i and names[i-1] >= name):
            raise ValueError("domain corpus order or syntax")
    _validated = frozenset(names)
    return _validated
