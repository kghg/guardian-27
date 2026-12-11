# Guardian 22.0 — security and engineering review

Baseline: exact Guardian 21.0 source archive, verified 155/155 previous inventory entries and ZIP CRC.

## Implemented
1. `signed_updates.read`: bounds regular-file snapshots using lstat, no-follow/nonblocking where available, fstat identity and size/time checks. Rejects changed paths, symlinks and FIFO in POSIX tests. Parent dirs must still be owner-controlled; no Windows reparse-point sandbox claim.
2. `visual_cascade`/`media_scan`: hash exact bytes and pass those immutable bytes to ONNX Runtime instead of reopening the path; 320 and 640 pins unchanged. Additional cold-start memory needed; no measured RSS claim. Other optional models still use path-based libraries and need equivalent isolation.
3. `media_scan`: NumPy prefilter of candidate columns using upstream 0.2 gate; same candidate order and original NMS/postprocessor; singleton protected. Exact results compared on ten synthetic arrays at both resolutions. Not a real accuracy dataset.
4. `secure_ipc`: named constants, helper functions, typed bounds, bounded decimal timestamps, nonce validation; wire protocol remains V2 with the same directional keys and random session. `guardian.py`: bounded config read. `process_lock`: reject nonregular file before and after open, detect path replacement when existing.
5. Current README streamlined; historical README archived, no old requirements removed.

## Actual evidence
111 unittest cases PASS (including four new cases), 16 JS test scripts PASS, legacy HTTP script PASS, 320 and dual isolated real inference (image/GIF/short video) PASS, Chromium DOM search fixture PASS (mock transport). Vault persistence test NOT RUN: administrator blocked navigation. Tests on synthetic samples; no installed extension or device proof. Swift/Kotlin not re-executed in Guardian. Logs in reports/V22_*.

Postprocessing-only benchmark: 50 iterations per synthetic tensor case, 16 survivors: 320 median 4.399 -> 0.107 ms, 640 median 17.835 -> 0.129 ms. Does not measure inference, browser display, energy or model accuracy. Whole media smoke timings are not a controlled before/after speed comparison.

## Dependency advisory: release blocker
Actual installed cryptography 46.0.4. Official changelog fixes CVE-2026-26007 in 46.0.5, CVE-2026-34073 in 46.0.6, CVE-2026-39892 in 46.0.7 and CVE-2026-69247 in 50.0.0. The described mechanisms concern binary ECC, certificate constraints, noncontiguous buffers, and PKCS7 decryption respectively; not evidence that Guardian's AES-GCM/Ed25519 calls are exploitable. Upgrade and full transitive/native advisory review required before release. PyPI 51.0.1 (2026-12-04) is a candidate, not a tested dependency. A pip download attempt returned no matching distribution in this environment; no version claim or lock substitution made.
Official sources: https://cryptography.io/en/latest/changelog/ ; https://pypi.org/project/cryptography/51.0.1/ . ONNX model trust and isolation: https://github.com/onnx/onnx/security . Keep original tested dependency pins for reproducibility only, not approval for production.

## Shared outstanding release gates
- This is a scoped review and hardening pass, not a complete independent penetration test, all-line formal audit, or proof of production readiness. No new coverage/accuracy claims.
- Installed Chrome/Safari extension, real sites, pre-request/pre-paint behavior, Shadow DOM including closed roots, dynamic search, iframes, full domain lists, privacy network traces, long live video/audio, OS sandbox, Windows/macOS and actual energy/thermal metrics are OPEN. Preserve protection and private data exclusions when refactoring.
- No reduction of strict-mode coverage, no removal of iframe search checks, no change to the personal rules or mandatory search redirect, no release signing claim. Model license/weight publisher verification remains pending.
- New hash inventories are local integrity checks, not external trust signatures. Old reports and prompts remain historical. Keep private artifacts private.
- Explicitly record NOT RUN or PARTIAL where hardware, access or dependencies are missing. Do not treat skipped as pass.
