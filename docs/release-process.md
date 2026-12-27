# Development release review

**Hold distribution.** لا تنشر هذه النسخة. The internal source rehearsal cannot approve a release. Review the exact commit and the actual platform archive independently. Keep a record of the commit, commands, environment, asset digests and failing checks with each review.

## Prepare and verify

1. On a clean Linux checkout run `bash tools/rehearse_source.sh`. It builds the same tracked Git tar twice, compares the bytes and SHA-256, checks license files and exercises a clean rules install from the extracted source. Record the printed commit and archive digest with the test output. Both temporary copies are discarded. This is an internal source check, not a signed installer. Restored binaries are outside the Git archive.
2. Follow [asset restoration](../LARGE_FILES.md) in a separate authorized staging environment. Run `python3 -BS maintenance/check_wheel_evidence.py` and `python3 -BS maintenance/check_repository.py`. Confirm the [component inventory](../sbom/sbom.cdx.json) against all final bytes including OS dependencies. Archive license texts and notices with the SBOM. Never ship a working directory, private configuration, trust store, logs or user data.
3. Execute all [verification commands](README.md#verification) with the five restored assets. Fail on any discrepancy. Compare paths against [classification](../maintenance/path-classes.tsv) separately. Follow [review rules](integrity-design.md) for additions and moves. Never regenerate digests on failure.
4. Run the complete Python suite and all JavaScript tests in isolated environments, then [synthetic checks](evaluation/README.md). Test clean install, browser enrollment, failure modes, upgrade, rollback and uninstall per platform. Capture only synthetic outcomes. Keep the old verified package and separate configuration backup until rollback is tested.
5. Require independent verification of the SHA-256 and signature of the final archive via [receipt verifier](../tools/verify_release.py) with a separately authenticated public key. Never accept a verification key supplied only in the archive. Keep offline signing keys separate from CI. On key loss or compromise freeze publication, notify maintainers privately, revoke trust, authenticate a replacement independently and repeat verification. Do not downgrade signed policy state. Treat the version labels in the [migration notes](MIGRATION_ROLLBACK.md) as historical. Read the installed manifest for the actual version.

## Evidence at the start of review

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

- [ ] Resolve [Clefspeare13 attribution](domain-source-review.md) before distributing the aggregate or derived browser rules. Check every model and native dependency against [notices](../sbom/THIRD_PARTY_NOTICES.md).
- [ ] Resolve [Pillow and Brotli exposure](media-dependencies.md), [optional dependency compatibility](dependency-review.md), outstanding security and quarantine gates. A successful PR run does not clear scheduled gates.
- [ ] Independently review [development baseline evidence](development-baseline.md) and the [Linux wheel transition](linux-wheel-target.md) for the release target. Verify all changes since the baseline, check coverage and authenticate the exact distribution separately. Historical Rev B source remains unavailable.
- [ ] Verify installed Chromium behavior, Windows TraceLogging, macOS, enforced Linux Bubblewrap and network attempts using [privacy criteria](privacy.md). Check local credentials, raw data and personal paths in the actual archive. Pattern scanning is incomplete.
- [ ] Obtain clean machine results, signed packages, complete SBOM, tested recovery and explicit owner approval of exact assets and notes. No platform support claim follows from portable fixtures alone.

## Storage decision

The three tracked 320n.onnx files in models/visual, models/visual-s2 and models/visual-dual matched by SHA-256 at 2f6134a. Each is 12150158 bytes. Verify with `sha256sum models/visual*/320n.onnx`. Two fewer physical copies could save 24300316 bytes before filesystem compression. Separate model paths, verification and read-only sandbox mounts still need regression testing. Keep all three. Do not replace them with links.

## Draft notes for review only

This development snapshot clarifies private reporting and component licensing, enforces ONNX opt-out during initialization and worker launches, checks tracked paths and exercises a temporary Linux rules environment. [Installation](installation.md) is for isolated evaluation. The [synthetic results](evaluation/README.md) do not establish real-world accuracy. The checklist above remains open. No public upgrade, signed binary or approved release version is offered.
