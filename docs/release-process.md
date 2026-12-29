# Development release review

**Hold distribution.** لا تنشر هذه النسخة. The internal source rehearsal cannot approve a release. Review the exact commit and the actual platform archive independently. Keep a record of the commit, commands, environment, asset digests and failing checks with each review.

## Prepare and verify

1. On a clean Linux checkout run `bash tools/rehearse_source.sh`. It builds the same tracked Git tar twice, compares the bytes and SHA-256, checks license files and exercises a clean rules install from the extracted source. Record the printed commit and archive digest with the test output. Both temporary copies are discarded. This is an internal source check, not a signed installer. Restored binaries are outside the Git archive.
2. Follow [asset restoration](../LARGE_FILES.md) in a separate authorized staging environment. Run `python3 -BS maintenance/check_wheel_evidence.py` and `python3 -BS maintenance/check_repository.py`. Confirm the [component inventory](../sbom/sbom.cdx.json) against all final bytes including OS dependencies. Archive license texts and notices with the SBOM. Never ship a working directory, private configuration, trust store, logs or user data.
3. Execute all [verification commands](README.md#verification) with the five restored assets. Fail on any discrepancy. Compare paths against [classification](../maintenance/path-classes.tsv) separately. Follow [review rules](integrity-design.md) for additions and moves. Never regenerate digests on failure.
4. Run the complete Python suite and all JavaScript tests in isolated environments, then [synthetic checks](evaluation/README.md). Test clean install, browser enrollment, failure modes, upgrade, rollback and uninstall per platform. Capture only synthetic outcomes. Keep the old verified package and separate configuration backup until rollback is tested.
5. Require independent verification of the SHA-256 and signature of the final archive via [receipt verifier](../tools/verify_release.py) with a separately authenticated public key. Never accept a verification key supplied only in the archive. Keep offline signing keys separate from CI. On key loss or compromise freeze publication, notify maintainers privately, revoke trust, authenticate a replacement independently and repeat verification. Do not downgrade signed policy state. Treat the version labels in the [migration notes](MIGRATION_ROLLBACK.md) as historical. Read the installed manifest for the actual version.

## Development review on 28 December 2026

**قرار المراجعة هو إبقاء النشر معلّقاً.** تطابقت بصمات التطوير والأصول الخمسة. لا تزال مراجعة حقوق التوزيع والاعتماديات والخصوصية واختبارات الأجهزة والتوقيع مطلوبة. لا تشارك أرشيف المصدر، فهو يتضمن سجلات قديمة تحمل مسارات عمل.

Scope is [803685b](https://github.com/kghg/guardian-27/commit/803685bd81a4668262ef8b0b49ddb840a4f66858) on Linux x86-64 with CPython 3.13.5. The [main checks](https://github.com/kghg/guardian-27/actions/runs/52245016705) and [PR checks](https://github.com/kghg/guardian-27/actions/runs/52219774958) cover a subset of the local tests. Repeat the checks on every proposed commit, including documentation changes.

| Evidence | Result and boundary |
| --- | --- |
| Development integrity | Policy v9 matched 239 entries. Maintenance matched 495 source entries and 539 with restored assets. Path classification covered 652 tracked files. These counts overlap. Classification does not authenticate the files. |
| Reporting | GitHub [private reporting status](https://api.github.com/repos/kghg/guardian-27/private-vulnerability-reporting) returned `enabled: true` on 28 December. The issue chooser and security policy point to the same private form. |
| Components | The repository check matched 41 Git identities. Five external files matched the literal restoration recipe and SBOM. The model check covered 12 records and wheel evidence covered 17. Native system dependencies and per-package inventories remain open. |
| Local regression | 236 Python tests, 70 maintenance tests and 30 JavaScript suites passed with external networking isolated. Portable CI fixtures cannot qualify a desktop platform. |
| Trial only | A fresh rebuild matched the source TAR, 51-entry extension ZIP, internal notice and checksum file. The source TAR includes historical evidence. The ZIP includes derived rules. Neither can be distributed. |
| Earlier scheduled failures | [Quarantine](https://github.com/kghg/guardian-27/actions/runs/52100874067) failed at approval and size limits. [Supply chain](https://github.com/kghg/guardian-27/actions/runs/52084844459) failed at metadata and native review. Both ran on earlier commits. Require fresh results on the target without relaxing limits. |

### Repeat the delivery check

Use an independently reviewed clean Linux checkout after verifying all five restored assets. Disconnect external networking. From the root, with private temporary storage outside the checkout, follow the [packaging prerequisites](packaging.md).

```bash
set -eu
umask 077
work=$(mktemp -d)
git rev-parse HEAD
python3.13 -IB tools/build_trial_kit.py "$work/kit"
python3.13 -IB maintenance/check_trial_delivery.py "$work/kit"
(cd "$work/kit" && sha256sum -c SHA256SUMS)
```

To check an existing kit, omit the build and give the verifier its directory. Never run scripts from the candidate or use its own checksum list as the trust anchor. The [verifier](../maintenance/check_trial_delivery.py) reads the current literal recipe as data, runs integrity and wheel checks, rebuilds from local Git and compares the exact four files without extracting the candidate. A changed recipe needs fresh review. Keep results private and dispose of temporary material after review.

### Historical paths in the source TAR

A tracked-text review found 14 workspace references in four records at the reviewed commit. Locations below are one-based. Withhold public packaging pending a separate decision on redacting the evidence or preparing a reviewed distribution file list.

| Record | Lines |
| --- | --- |
| [Rev A Python](../reports/hardening_rev_a/guardian-python-full.txt) | 24, 27, 35, 38, 46, 54 |
| [Rev B Python](../reports/REV_B_EVIDENCE/guardian-python.txt) | 24, 27, 35, 43 |
| [Rev B preflight](../reports/REV_B_EVIDENCE/pair-preflight-first.txt) | 12, 15, 18 |
| [Search run](../reports/security-runs/20261206T100331Z-60315ed4.jsonl) | 93 |

Apply the [redaction policy](history/redaction-policy.md) to excerpts. Preserve failure evidence. Earlier Git history retains original values. Review temporary paths, nested logs, binary metadata and final archives separately. The [credential pattern check](../maintenance/check_repository.py) found no match in tracked text within its limited scope. It cannot certify absence of secrets.

## Historical failures before development rebaseline

At [f6b4388](https://github.com/kghg/guardian-27/commit/f6b438890ea09ff3b5a45feb857963ecbea78fb2), with all five assets restored, the protected map differed on 43 of 239 paths, including one missing legacy wheel. The full maintenance map differed on 54 of 539 paths. These sets overlap. The source-only and full inventory commands exited 2 and the policy command exited 1. Run each independently and retain failures. The [quarantine run](https://github.com/kghg/guardian-27/actions/runs/51939508119) and [supply-chain review](https://github.com/kghg/guardian-27/actions/runs/51923880254) failed their final gates. Recheck both against the proposed release.

## Recovery rehearsal

On a disposable system without external network access, run these checks from the repository root with the approved test interpreter and restored fixtures.

```sh
python -B -m unittest discover -s tests -p 'test_supply_chain.py'
python -B -m unittest discover -s tests -p 'test_v4.py'
```

The [receipt tests](../tests/test_supply_chain.py) use ephemeral keys. The [signed rules tests](../tests/test_v4.py) exercise tamper rejection and monotonic sequence enforcement. Neither establishes recovery of an installed application.

For a real upgrade, record the old package hash, active policy sequence and extension ID. Back up private settings offline. Stage the replacement separately, verify the receipt and test a neutral query, authorized origin and denied origin. Stop on unexpected decisions, identity changes or loss of isolation. To roll back, stop the new process and restore a previously verified, still-safe application and compatible settings. Never restore an older sequence counter. If old rules are needed, review them and sign a new bundle at a higher sequence. Restart, reload test tabs, repeat the checks and confirm the older signed bundle is rejected. If no safe package exists, keep distribution frozen.

## Blocking checklist

**النشر معلّق.** استبعدنا سياسة البحث المجمّعة من تجربة منفصلة بموافقة المالك. لا تزال النسخة الكاملة تتضمن المشتقات، ولا يجوز نشرها.

Use one record per target commit. Attach the command, platform and result to each checked item. Reopen affected checks after changes. The [nine-section review](project-review.md) and [roadmap](roadmap.md) cover development scope.

### Baseline at 1a56d48 on 28 December 2026

The [main run](https://github.com/kghg/guardian-27/actions/runs/52315467499) had four successful jobs and a cancelled macOS job without step logs before retry. The retry subsequently passed all five jobs. Repeat on every proposed target. Open proposals [#1](https://github.com/kghg/guardian-27/pull/1), [#2](https://github.com/kghg/guardian-27/pull/2) and [#3](https://github.com/kghg/guardian-27/pull/3) address optional dependencies. The only public release observed was the Rev N asset collection. The public repository still had an outdated private label in About.

Local verification after restoring five assets matched 239 protected digests, 539 maintenance entries, 17 wheel records and 12 model records. The path check covered 655 files. These results concern development integrity only.

The [source record generator](../tools/build_locked_policy.py) consumes 2,348 records with 919 unique terms. The [manifest](../extension/manifest.json) loads the resulting data and enables four related rule sets with 400, 400, 5,244 and 5,244 rules. These are route and frame variants. The [inventory](../sbom/sbom.cdx.json) flags the PDF for rights review. See [policy provenance](SEARCH_REDIRECT.md) and [third-party notices](../sbom/THIRD_PARTY_NOTICES.md). Excluding the PDF alone leaves the derived data. Removing all derivatives would change mandatory search protection.

Recheck with `node tests/test_locked_search.js` and `python3 -BS tests/test_locked_dnr.py`. Both passed locally at this baseline, including 4,595 Python route cases. Chromium admission remains unverified. With the ten pinned source inputs from the [comparison procedure](domain-source-review.md), the current 67,398-entry delta reproduced. Restricting the aggregate to independently supported entries lost coverage of 1,640 suffixes. Dropping the aggregate lost 22,335. Neither simulation added coverage or changed installed policy. Neither measures user accuracy.

### Owner direction and current disposition

The owner confirmed that the PDF was collected from external sources. No blanket rights were granted. The owner now requires all words in the internal integrated build and has not authorized publication. The following measurements describe the earlier control only. [PR #56](https://github.com/kghg/guardian-27/pull/56) produces a separate, unsigned experiment. It excludes all PDF sections and the disputed aggregate. It retains 160 of 919 historical query matches, with 1,661 raw suffix losses and zero expansion in the measured domain union. No deployed protections were replaced. The ordinary development source TAR and extension ZIP still contain restricted inputs. Do not ship either.

The [Linux review](https://github.com/kghg/guardian-27/actions/runs/52367456063) exercised the development worker in two modes. Its independent gates job failed. Keep the three decision types separate. A blocked Torch package is a size limit, unresolved advisories and native findings need engineering review, and owner approval can only follow all technical gates.

### P0 · Distribution prerequisites

The [integrated review](project-review.md) verifies an internal source tree only. The companion [rules dependency inventory](../review/rules-external.json) covers three separately installed wheels, two native objects and five notices. It does not clear system libraries, hybrid media, native linkage or the repository-wide quarantine. The eight human gates cannot be satisfied by a successful download.

- [ ] Establish documented authority and terms for the policy PDF, extracted records, generated JS, all rule variants, custom lists and exclusions. Keep all mandatory records active. Verify the [integrated build](../review/README.md) and [rights ledger](../review/WORD-RIGHTS.md). Hold public distribution while grants are unresolved. Compare accepted and rejected queries and browser admission against the baseline.
- [ ] Record successful regression, Linux installation and portable Ubuntu, Windows and macOS jobs on the target. Keep infrastructure cancellations distinct from test failures.
- [ ] Obtain fresh passing candidate quarantine and supply-chain runs on the target. Record collection failures, compatibility failures and outstanding human approvals separately. Preserve size, origin and digest checks.

- [ ] Clear historical paths in distribution inputs under separate review. Recheck all final contents for credentials and personal data.
- [ ] Revalidate [contribution instructions](../CONTRIBUTING.md), [private reporting](../SECURITY.md), [support](../SUPPORT.md) and [issue templates](../.github/ISSUE_TEMPLATE) against the candidate. Confirm private reporting is enabled before directing researchers there.

- [ ] Preserve the recovered [Clefspeare13 MIT notice](../third_party/licenses/Clefspeare13.txt). Resolve [aggregate and derived rule rights](domain-source-review.md) before redistribution. Check every model and native dependency against [notices](../sbom/THIRD_PARTY_NOTICES.md).
- [ ] Resolve [Pillow and Brotli exposure](media-dependencies.md), [optional dependency compatibility](dependency-review.md), outstanding security and quarantine gates. A successful PR run does not clear scheduled gates.
- [ ] Independently review [development baseline evidence](development-baseline.md) and the [Linux wheel transition](linux-wheel-target.md) for the release target. Verify all changes since the baseline, check coverage and authenticate the exact distribution separately. Historical Rev B source remains unavailable.

### P1 · Platform and recovery evidence

- [ ] Compare synthetic accuracy, unknowns, performance, resource use and archive size by mode and language against the baseline. Record all failed and skipped tests. Run full Python, maintenance and JavaScript suites with verified assets.
- [ ] Demonstrate clean install, enrollment, interrupted upgrade, token loss, damaged settings, rollback, removal and reinstall on each claimed platform. Check Arabic and English recovery instructions.
- [ ] Verify installed Chromium behavior, Windows TraceLogging, macOS, enforced Linux Bubblewrap and network attempts using [privacy criteria](privacy.md). Check local credentials, raw data and personal paths in the actual archive. Pattern scanning is incomplete.

### P2 · Final review

- [ ] Rebuild the exact distribution twice. Compare bytes and inspect each shipped file against the package SBOM, hashes, source, license and notices. Identify optional downloads and repository-only inputs separately.
- [ ] Verify the signature with an independently authenticated key and rehearse key loss. Review version, platform matrix, limitations, pilot evidence and rollback notes. Keep any unsigned artifacts internal.
- [ ] Obtain clean machine results, signed packages, complete SBOM, tested recovery and explicit owner approval of exact assets and notes. No platform support claim follows from portable fixtures alone.

## Storage decision

The three tracked 320n.onnx files in models/visual, models/visual-s2 and models/visual-dual matched by SHA-256 at 2f6134a. Each is 12150158 bytes. Verify with `sha256sum models/visual*/320n.onnx`. Two fewer physical copies could save 24300316 bytes before filesystem compression. Separate model paths, verification and read-only sandbox mounts still need regression testing. Keep all three. Do not replace them with links.

## Draft notes for review only

Guardian 27 is a development snapshot for isolated evaluation. It includes bilingual setup instructions, a temporary Linux rules service, ONNX telemetry opt-out at startup and worker launch, and offline checks for internal source and extension builds. Start with the [installation guide](installation.md) and [privacy limits](privacy.md). No public installer, approved version or upgrade path is available.

The [synthetic IPC study](evaluation/ipc/README.md) blocked all 12 temporary search markers per mode and allowed the same markers as short page text. These results describe different decision thresholds. They cannot estimate protection on real pages, video or user traffic. Media coverage, distribution rights, dependency reviews, platform isolation and signed recovery remain open. Do not deploy or redistribute these builds.
