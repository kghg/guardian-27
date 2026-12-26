# Public domain list substitution review

On 26 December 2026 GitHub still returned HTTP 403 with reason tos for the Clefspeare13 repository. The [notice gap](../sbom/THIRD_PARTY_NOTICES.md) remains. No substitute copyright text is asserted. Block distribution of the derived list and browser rules pending rights clearance or a validated rebuild.

The [source ledger](../policy/domain_public/provenance.json) pins a merged StevenBlack snapshot. Removing that entire input avoids relying on uncertain contributor boundaries but also loses other contributors. Comparing the existing 67,398 adult delta entries against the pinned HaGeZi input left 22,335 without exact or parent coverage by that input. This is a source coverage comparison, not a measured false negative rate or a count attributable to Clefspeare13 alone. No replacement was activated.

From the repository root, supply the directory with the pinned originals as the first argument. This read-only comparison prints counts only.

```sh
python -B - "$SOURCE_DIR" <<'PY'
import hashlib, json, sys
from pathlib import Path
from tools.build_public_domain_lists import parse, covered
root = Path("policy/domain_public")
ledger = json.loads((root / "provenance.json").read_text())
for name, meta in ledger["sources"].items():
    raw = (Path(sys.argv[1]) / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != meta["sha256"]:
        raise SystemExit("source mismatch")
    if name == "hagezi-nsfw.txt":
        replacement = parse(raw)
delta = set((root / "adult_public.txt").read_text().splitlines())
print(len(delta), sum(not covered(d, replacement) for d in delta))
PY
```

Before replacing the aggregate, obtain contributor-separated originals with complete notices, compare both parent and child coverage, review protected exceptions and false positives, and rebuild the runtime lists and DNR together. Update the SBOM and notices with that reviewed change.
