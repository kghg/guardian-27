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

## Reproducible contributor comparison

The [offline review tool](../maintenance/check_rights_evidence.py) is a diagnostic. It never activates a replacement. From a verified checkout with [large assets restored](../LARGE_FILES.md), stage the following separately in a directory outside the repository. Use the raw bytes without changing line endings.

- The three files under their recorded names from the [source ledger](../policy/domain_public/provenance.json).
- Each of the six [pinned contributor directories](https://github.com/StevenBlack/hosts/tree/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn) supplies one file called `hosts`. Save each under its directory name, exactly as listed in `LAYERS`.
- Save the 6 October 2021 file linked above as `oct6`.

```sh
set -eu
python3 -BS maintenance/check_wheel_evidence.py
python3 -BS maintenance/test_rights_evidence.py
python3 -BS maintenance/check_rights_evidence.py "$SOURCE_DIR"
```

On 27 December the original public adult and bypass layers reproduced the installed suffix sets and parsed DNR rules. The six-layer union contains seven names missing from the aggregate, which has one other name. Removing a contributor by string subtraction would also discard overlapping independent contributions. The narrower simulation keeps only entries supported by both the original aggregate and another contributor, then reapplies HaGeZi, existing base coverage, protected names, exclusions and minimization. It still consults the aggregate, so it cannot serve as a clean replacement build.

| Adult delta scenario | Entries | DNR groups | Baseline suffixes losing coverage | Newly covered suffixes |
|---|---:|---:|---:|---:|
| Current | 67,398 | 135 | 0 | 0 |
| Exclude entries lacking independent support | 65,830 | 132 | 1,640 | 0 |
| Omit the entire StevenBlack aggregate | 45,082 | 91 | 22,335 | 0 |

A retained child cannot replace its parent. Losing 1,640 suffixes while removing 1,568 net entries reflects 72 more-specific entries exposed by minimization. These are set comparisons before runtime exceptions. They cannot predict user exposure or false-negative rates. Keep current filtering unchanged. A release needs a rights decision or a separately sourced rebuild with browser, engine and exception testing.

## Model and archive evidence

All 12 model records in the [SBOM](../sbom/sbom.cdx.json) matched restored or tracked bytes. The tool also compares three 320n files with the embedded wheel member and checks both NudeNet AGPL notices. Retain the [upstream licensing caveats](../sbom/THIRD_PARTY_NOTICES.md). In particular, technical identity does not resolve the NudeNet MIT metadata conflict, viddexa base-model terms, or source obligations.

The whisper.cpp 1.9.6 ZIP root license matched [WHISPER-LICENSE.txt](../models/audio-candidate/WHISPER-LICENSE.txt). Keep all six license files in that ZIP including the Go binding, chessboard example and three test normalizers. Neither Core ML encoder archive contained a filename bearing “license”. Preserve accompanying notices and verify conversion rights before packaging. LiteRT 2.4.1 carries an Apache license text. Audit embedded dependencies and YAMNet labels separately. Keep Silero and Whisper conversion credits with any redistribution. No model was executed to infer license status.
