"""Rev O public-list domain layer (StevenBlack porn-only + HaGeZi NSFW delta, HaGeZi DoH/VPN/proxy bypass).
Exact label-suffix lookup, pinned by SHA-256 like domain_expansion; no network, no URL logging."""
from pathlib import Path
from hashlib import sha256
from bounded_file import read
from domain_expansion import valid_domain
ROOT = Path(__file__).resolve().parent / "policy/domain_public"
PINS = {
    "adult_public.txt": ("79e8d26854f90f076cde272225c641a933de1f7294209f480a5f90dd8b96ef4a", 67398),
    "bypass.txt": ("663a7797ba86ecf1b779160a1b53039c48d6fc89471030eb290e54e98f118c75", 15790),
    "exceptions.txt": ("476f7d877c575a2a9787bfd658118e753640f951a85c94c16d4ba659cc3a0283", 2),
}
_cache = {}

def load(name, root=ROOT):
    key = (str(root), name)
    if key in _cache:
        return _cache[key]
    expected, count = PINS[name]
    raw = read(Path(root) / name, 4 * 1024 * 1024)
    if sha256(raw).hexdigest() != expected or not raw.endswith(b"\n"):
        raise ValueError("public domain list integrity")
    names = raw[:-1].decode("ascii").split("\n")
    # Content was validated by tools/build_public_domain_lists.py and is pinned by SHA-256 above.
    if len(names) != count:
        raise ValueError("public domain list content")
    _cache[key] = frozenset(names)
    return _cache[key]
