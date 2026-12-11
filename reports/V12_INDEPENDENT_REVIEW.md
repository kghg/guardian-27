# Guardian 12.0 — Security & Architecture Review

Date: 2026-12-06. Scope: exact supplied `guardian-12.0-protection.zip`, unchanged. SHA-256: `89461179cad488cfd2bcae57853e1d7b3d8e26545f1509ba0bd334de1c858bf4`. 206 ZIP entries, CRC clean. Review is targeted static analysis of security-sensitive first-party paths plus rerun of existing tests; not certification, exhaustive line-by-line review, independent binary audit, live penetration test or production acceptance.

## Verification evidence

- `python tools/check_locked_policy.py`: 27/27 digests match (not an external signature).
- `python tools/verify_runtime_wheels.py wheelhouse` and `python tools/verify_wheel.py wheelhouse/nudenet-3.4.2-py3-none-any.whl`: five bundled wheel digests match existing reviewed manifests. These checks do not establish current vulnerability status.
- `models/visual/320n.onnx` equals wheel member SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.
- `python tests/test_v4.py`, `test_v5.py`, `test_v6.py`, `test_v7.py`, `test_v8.py`, `test_v12.py` (under tests/): 18+17+5+12+6+4 = 62 unittest cases passed. `python tests/test_server.py`: zero problems. Six Node suites passed: test_privacy_broker, test_admin_guard, test_admin_broker, test_policy (9 vectors), test_locked_search, test_local_player. 13 suites total. Browser API tests use mocks/VM; Python network test uses actual loopback plus denied calls. Model/decoder tests may use fixtures. No new live or real-model accuracy claim.

## Data paths

| Path | Evidence / behavior |
|---|---|
| Local classification | extension/background.js `api`, `endpoint`, `beat`; server.py `main`, Handler: text/media/query to 127.0.0.1, token, no redirects, no-store. |
| External CDN | background.js `checkMedia`: disabled by default; opt-in only, fixed HTTPS CDN host allowlist, no cookies/referrer/redirect. Full publisher URL requested; may contain identifiers, server sees IP/time. |
| Cache / blob | content.js `localSource`: data URLs, same-origin cached content, blobs; avoids controlling service worker for HTTP cache fetch. |
| Fixed reminder | background.js and locked_search.js: fixed YouTube navigation without query appended; normal YouTube traffic remains. |
| Setup | tools/install_local.py: optional PyPI download; tools/prepare_models.py explicit Hugging Face downloads. Separate setup, not runtime inference. |
| Management example | deploy/chrome_policy.json uses Google update URL and placeholder extension ID; not applied. |
| Native | media_scan.py disables ORT telemetry; local_models.py uses offline settings; runtime_privacy.py audit hook not OS sandbox. Native libraries and subprocesses not network-traced. |
| Local persistence | guardian.py: bounded in-memory events, HMAC keys, safe media cache off by default; temp files and explicit silent clip export may persist; normal browser history/cache outside Guardian control. |

No deliberate external AI inference, analytics or raw-content upload found in reviewed first-party runtime paths. Cannot certify zero external transmissions by whole installed system. Do not conflate normal publisher/YouTube browsing with cloud classification.

## Findings (priority estimates, not CVSS)

| ID | Priority | Finding and remediation |
|---|---|---|
| A01 | High | Python audit hook covers Python socket events only. Apply OS-enforced no-egress worker sandbox, isolate subprocess/native libraries; trace actual traffic with synthetic content. Linux systemd template not validated, allows Unix sockets and loopback. |
| A02 | High | Publisher refetch remains opt-in, normal YouTube navigation and setup downloads external. For strict local classification forbid publisher refetch via enforced policy; clearly separate setup, updates and browsing; no cloud adapters in strict build. Expect lower media coverage. |
| A03 | High | `content.css` / `content.js` use page-visible data attributes, asynchronous mutation handling; not atomic pre-render/audio or privacy boundary. Test hostile page, shadow/iframe/media lifecycle; use browser-owned enforcement/rendering where supported. |
| A04 | High | Local API uses HTTP loopback bearer token stored in config and extension local storage, not authenticated server identity; any extension origin accepted when list empty (token still required), options permit different local port. Pin actual origin, use privileged native messaging or authenticated IPC, OS secret storage/ACL; reject unauthorized peers. |
| A05 | High | `admin_guard.js` salted PBKDF2 600k and cooldown good for ordinary UI, but verifier/state/clock in mutable browser environment; OS admin/dev tools not a trusted boundary. Use OS credential storage and authorized managed device policy, separate admin account and documented recovery; never claim owner cannot remove. |
| A06 | High | `policy/integrity.json` mutable alongside code; digest checks manual. Sign release externally, trusted public key and verified install/update; protect trust state and separate signing key from runtime. `setup_hybrid.py` creates local private key: move it out of runtime access after provisioning. |
| A07 | High | `guardian.py` optional `trusted_local_model` uses `joblib.load`; unsafe deserialization if an untrusted model is allowed. Remove legacy pickle path from strict release or isolate reviewed import; default off. `text_ml.py` also contains legacy loader. |
| A08 | High | Range/unpinned dependencies in requirements, partial wheelhouse, setup optional downloads not fully hash-locked. Create platform-specific lockfiles, SBOM, verify all wheel hashes, run pip-audit/OSV plus native library advisories. No full CVE scan run; pip-audit/strace absent. |
| A09 | High | FFmpeg/OpenCV/Pillow/Tesseract process untrusted media. File/pipe protocol allowlists and bounds help but no proven OS decoder sandbox, and local file access must be minimized. Dedicated worker, read-only input, no home/secret mounts, CPU/memory/time limits, fuzz malformed media. |
| A10 | Medium/high | Media temporary files and explicit export persist locally; crashes may retain files. Use private ephemeral directories, OS permissions, encrypted storage where appropriate, cleanup, no raw logs; do not promise secure erase. |
| A11 | Medium/high | Broad all-site, all-frame content script permissions; page text/decisions visible in DOM, page can observe changes. Minimize permissions and scope, review data boundaries, protect private browsing separately. |
| A12 | Medium/high | Performance/DoS: bounded queues and HTTP concurrency but no sustained workload/hostile input validation across all surfaces. Test large pages, decoder pressure, memory/CPU, stale policy, LCP/INP and power. |
| A13 | Medium | Architecture is partially portable: shared pure decision vectors and mandatory search contract, but no universal plugin API, browser-specific enforcement and Python-native modules. Define versioned provider/platform interface and conformance tests; cloud mode separately designed with explicit consent and never fallback for local-only. |
| A14 | High | Local long-video export is not live website playback; no full audio classifier; fixed reminder may be blocked in strict mode. No broad allowlist; design independently scoped reminder surface and test. |

## Release decision

Development/experimental source only. Existing protections and test results are useful, but no production security/privacy acceptance. No claim of malicious code detected or absence of all malware; no independent examination of native binary internals. Not a zero-egress proof. No modifications to source ZIP performed. Next acceptance: OS network deny and captured egress test (normal/failed inference, setup disabled); signed release and lockfiles; secure local IPC and secret separation; isolated media workers; live installed extension; real accuracy, UX and energy tests. Keep mandatory search policy and all source records intact, local-only default, authorized recovery, and performance budgets. Native Android/iOS/macOS/Windows/Linux/TV ports require platform-specific enforcement and conformance.

Public supply-chain guidance consulted: https://docs.pypi.org/using-pypi/package-security/source-code-security/ ; https://pillow.readthedocs.io/en/stable/handbook/security.html ; https://github.com/microsoft/onnxruntime/security/advisories . Public guidance is not a vulnerability scan of this project.
