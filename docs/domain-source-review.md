# Public domain list substitution review

## Notice recovered on 27 December 2026

**التوزيع ما زال معلّقاً.** استُعيد إشعار MIT التاريخي، ويجب إبقاؤه مع القوائم المشتقة. ما زالت حقوق توزيع المجموعة الكاملة بحاجة إلى مراجعة.

The [original API](https://api.github.com/repos/Clefspeare13/pornhosts) still reports a TOS block. Three public copies of author commit `94965d47b904561480ee605f4edf316ad4fb80f3` dated 25 July 2019 preserve the same [MIT text](../third_party/licenses/Clefspeare13.txt). Compare [funilrys](https://github.com/funilrys/pornhosts/blob/94965d47b904561480ee605f4edf316ad4fb80f3/LICENSE), [matlads](https://github.com/matlads/pornhosts/blob/94965d47b904561480ee605f4edf316ad4fb80f3/LICENSE) and [steenn23](https://github.com/steenn23/pornhosts/blob/94965d47b904561480ee605f4edf316ad4fb80f3/LICENSE). These share Git history. They are not independent grants.

- Exact LICENSE blob `bf0c048ace6463ae87357e84f3cf60fbd9fffd4b`, 1,070 bytes, SHA-256 `57558ab63f1416709397f695540eb21854fdd10e55e7fce3a8b85554265c7a76`. Check with `git hash-object third_party/licenses/Clefspeare13.txt` and `sha256sum third_party/licenses/Clefspeare13.txt`.
- The [6 October 2021 StevenBlack input](https://github.com/StevenBlack/hosts/blob/3fa0d7ea1824b218a390fe2949f65b0ef5ca5294/extensions/porn/clefspeare13/hosts) identifies 5 October build 278 and MIT. SHA-256 `8fd093c5a91396d6c0afa16e7403d073dedbac165129aa32bbd1fc7a28ec8e0b`. The [10 October tree](https://github.com/steenn23/pornhosts/blob/1fff69c7bdfaf53fb3907e494d4d25e3af53aaff/LICENSE) still carries the matching MIT blob. A [14 October change](https://github.com/steenn23/pornhosts/commit/0fdac71f2ac37eb6b9acd36bf8c8bf27d788b3a9) introduces CC BY-SA 4.0 in that history. Do not extend the historical MIT finding to later builds.
- The [pinned layer](https://github.com/StevenBlack/hosts/blob/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn/clefspeare13/hosts) still identifies MIT and build 278. SHA-256 `0af2d8d380778600b3865131eaf1d88f94479e96afabb0ff4d5537afb7923ca1`. Using the [builder](../tools/build_public_domain_lists.py) parser, all 20,151 valid names occur in the earlier 30,812-name set. The 10,661 removed names are excluded from this comparison of retained entries. The input files differ byte-for-byte.

The previous missing-text issue is resolved. The blocked origin prevents direct authentication of its build process. Preserve the [layer credits](../sbom/THIRD_PARTY_NOTICES.md) and review contributor rights, the modified aggregate, source obligations and generated DNR before shipping. No list was changed.

## Earlier whole-source comparison

On 26 December 2026 GitHub still returned HTTP 403 with reason tos for the Clefspeare13 repository. At that review the complete MIT notice was missing. Block distribution of the derived list and browser rules pending rights clearance or a validated rebuild.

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
