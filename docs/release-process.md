# Development release review

**Hold distribution.** لا تنشر هذه النسخة. The internal source rehearsal cannot approve a release. Review the exact commit and the actual platform archive independently. Keep a record of the commit, commands, environment, asset digests and failing checks with each review.

## Prepare and verify

1. On a clean Linux checkout run `bash tools/rehearse_source.sh`. It builds the same tracked Git tar twice, compares the bytes and SHA-256, checks license files and exercises a clean rules install from the extracted source. Only a digest is printed. Both temporary copies are discarded. This is an internal source check, not a signed installer. Restored binaries are outside the Git archive.
2. Follow [asset restoration](../LARGE_FILES.md) in a separate authorized staging environment. Run `python3 -BS maintenance/check_wheel_evidence.py` and `python3 -BS maintenance/check_repository.py`. Confirm the [component inventory](../sbom/sbom.cdx.json) against all final bytes including OS dependencies. Archive license texts and notices with the SBOM. Never ship a working directory, private configuration, trust store, logs or user data.
3. Execute all [verification commands](README.md#verification) with the five restored assets. Fail on any discrepancy. Compare paths against [classification](../maintenance/path-classes.tsv) separately. Follow [review rules](integrity-design.md) for additions and moves. Never regenerate digests on failure.
4. Run the complete Python suite and all JavaScript tests in isolated environments, then [synthetic checks](evaluation/README.md). Test clean install, browser enrollment, failure modes, upgrade, rollback and uninstall per platform. Capture only synthetic outcomes. Keep the old verified package and separate configuration backup until rollback is tested.
5. Require independent verification of the SHA-256 and signature of the final archive via [receipt verifier](../tools/verify_release.py) with a separately authenticated public key. Never accept a verification key supplied only in the archive. Keep offline signing keys separate from CI. On key loss or compromise freeze publication, notify maintainers privately, revoke trust, authenticate a replacement independently and repeat verification. Do not downgrade signed policy state. See [rollback guidance](MIGRATION_ROLLBACK.md).

## Blocking checklist

- [ ] Resolve [Clefspeare13 attribution](domain-source-review.md) before distributing the aggregate or derived browser rules. Check every model and native dependency against [notices](../sbom/THIRD_PARTY_NOTICES.md).
- [ ] Resolve [Pillow and Brotli exposure](media-dependencies.md), [optional dependency compatibility](dependency-review.md), outstanding security and quarantine gates. A successful PR run does not clear scheduled gates.
- [ ] Close [unexplained pre-import differences](integrity-review.md), verify the [Linux wheel transition](linux-wheel-target.md) and approve coverage separately. Do not silently accept subsequent socket test or documentation edits.
- [ ] Verify installed Chromium behavior, Windows TraceLogging, macOS, enforced Linux Bubblewrap and network attempts using [privacy criteria](privacy.md). Check local credentials, raw data and personal paths in the actual archive. Pattern scanning is incomplete.
- [ ] Obtain clean machine results, signed packages, complete SBOM, tested recovery and explicit owner approval of exact assets and notes. No platform support claim follows from portable fixtures alone.

## Storage decision

The three tracked 320n.onnx files in models/visual, models/visual-s2 and models/visual-dual matched by SHA-256 at 2f6134a. Each is 12150158 bytes. Verify with `sha256sum models/visual*/320n.onnx`. Two fewer physical copies could save 24300316 bytes before filesystem compression. Separate model paths, verification and read-only sandbox mounts still need regression testing. Keep all three. Do not replace them with links.

## Draft notes for review only

This development snapshot clarifies private reporting and component licensing, enforces ONNX opt-out during initialization and worker launches, checks tracked paths and exercises a temporary Linux rules environment. [Installation](installation.md) is for isolated evaluation. The [synthetic results](evaluation/README.md) do not establish real-world accuracy. The checklist above remains open. No public upgrade, signed binary or approved release version is offered.
