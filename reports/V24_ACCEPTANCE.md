# Guardian 24.0 — verified cryptography upgrade

## Scope
Based on Guardian 23.0 (all 170 prior integrity entries matched). This is a targeted dependency upgrade, not a complete security audit. No changes to filtering policy, visual model weights, IPC protocol or privacy settings. Basar's iOS runtime is not upgraded with a Linux Python wheel.

## Provenance and installation
- Exact uploaded wheel: `cryptography-51.0.1-cp311-abi3-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` (4,884,956 bytes).
- SHA-256 `aed7bd2c5880af4e8dca50e56433c2f796a024fd6320f6eec904e228fccecae9` matches the official PyPI release-file checksum. PyPI reports Trusted Publishing and publisher attestation verification on 2026-12-04; no independent Sigstore verification performed here. Source: https://pypi.org/project/cryptography/51.0.1/ . Archive CRC passed.
- Installed wheel offline in a separate venv, tested with its site-packages prepended through PYTHONPATH to the existing CPython 3.13.5 runtime. Confirmed imported cryptography 51.0.1 and cffi 2.0.0. See `V24_ENVIRONMENT.json`. Existing other dependencies were reused; no complete clean install or complete dependency lock approval.
- Updated both reference requirements, bundled candidate hash inventory, runtime downloads and integrity inventory. `tools/install_local.py` rejects an approved lock without a hash-pinned cryptography 51.0.1 entry before creating the installation directory. The complete independently reviewed platform-specific lock is STILL required; the bundled candidate inventory is not sufficient for installation. This guard applies to this installer, not arbitrary manual launch of an older Python environment. Verify imported version before actual deployment. Obtain platform-specific wheels for other OS/architectures.

## Executed regressions
- `PYTHONPATH=<isolated-wheel-site-packages> python -m unittest discover -s tests`: 116/116 PASS. First run (114 cases) had one expected inventory-count failure due to the sixth bundled wheel; retained in `V24_PYTHON_INITIAL.txt`. Updated test verifies the exact six package names and official crypto digest; added AES-GCM known-answer/tampered-tag and rejection of old installer lock. Re-run passed. Existing real IPC interop, replay across restart and Ed25519 signature tests included.
- All 17 `tests/test_*.js` scripts passed (see raw logs).
- `python tools/real_isolated_smoke.py --visual-mode 320n` and `--visual-mode dual`: PASS, actual NudeNet, isolated Linux server, encrypted requests, synthetic neutral image/GIF/video; not accuracy or comparative performance evidence.
- `python tools/verify_runtime_wheels.py wheelhouse`: PASS for all five listed reference downloads, plus NudeNet covered by existing wheel inventory. 4,595 regex cases are not installed browser DNR verification.

## Release blockers
The previously identified cryptography version-upgrade gate is satisfied for the tested Linux CPython environment only. Full current CVE/SBOM/transitive/native library review and independently approved complete offline locks remain open. No real installed Chrome, Safari/iOS, Windows/macOS, network capture, decoder sandbox, pre-paint guarantees, battery/thermal, live-video/audio, or independent penetration test completed in this pass. Existing V23 requirements remain in effect. The local hash inventory is not a publisher signature. Do not deploy production merely because the tests pass. Keep owner-authorized recovery and no raw personal-content logs. No remote repository changed.
