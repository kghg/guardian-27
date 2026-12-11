# 27.0 Rev N (2026-12-11) — Rev M + official Rev N patch + Rev N+ hardening
Full evidence: final/REPORT.md (audit package). Summary:
- Official owner patch `rev-m-to-rev-n.patch` applied unchanged (6 fixes: spaced/leet regression, personal-topic stretching, whisper threads, body-read deadline, per-token memo, TRANSIENT_UNKNOWN retry).
- **Locked search pre-request layer fixed.** Real Chromium 156 rejects all 800 regex rules in `locked_search_dnr.json` / `locked_search_frames.json` (RE2 memoryLimitExceeded), so Rev M never redirected before the request left the browser. New additive, Chromium-admissible urlFilter rulesets `locked_search_dnr_compat.json` / `locked_search_frames_compat.json` (built by `tools/build_locked_dnr_compat.py` from the unchanged locked records; 5,244 + 5,244 rules). Test: `tests/browser_locked_dnr_compat.py` (27,662/27,662 matched, 0 false positives vs the JS policy on 73,325 benign queries).
- Locked search JS: spaced-leet joined runs, digit/symbol runs no longer break early, RLO/bidi reversal check. Adversarial (908 terms): spaced-leet 46→696/718, RLO 35→908/908, 10 engines 75%→99.0%.
- Optional reviewed fuzzy false-positive exception layer `extension/locked_search_fuzzy_exceptions.js` (143 English words; versioned, separate from locked bytes). Benign dictionary FP 489→346 /73,662.
- Dependencies at latest official releases (PyPI SHA-256 verified): onnxruntime 1.32.0, numpy 2.5.5, opencv-python-headless 5.1.0.95, cryptography 51.0.1, protobuf 7.37.0, … Pillow 13.0.0 built from the official sdist without FreeType → no Brotli (CVE-2026-111497) linked. Complete 16-wheel runtime closure in `wheelhouse/`.
- New `maintenance/update_check.py` (PyPI, GitHub releases, Hugging Face, nodejs.org, npm, OSV) + weekly low-priority schedules in `maintenance/schedule/`; staging only with `--approve <plan_sha256>`; 11 mocked tests.
- Test fixes: OCR test works without FreeType; `browser_v26_installed.py` compares against manifest version.
- Unchanged: locked records/terms (`locked_search_data.js` sha256 fc29f010…, 2,348 records / 919 terms), original DNR files, owner policy. `policy/integrity.json` NOT re-locked (owner decision).

# 27.0 — local audio and expanded domain candidate
See reports/V27_ACCEPTANCE.md.

# 26.0 — lossless Unicode packaging and bounded admission
See reports/V26_ACCEPTANCE.md.

# 25.0 — audit-driven engineering and coverage hardening
See reports/V25_ACCEPTANCE.md for implemented changes, evidence and open gates.

# 24.0 — verified cryptography dependency upgrade
- Bundled official hash-verified 51.0.1 Linux CPython abi3 wheel, upgraded pins and reject older installer lock. Added version, AES-GCM and supply-chain regressions.
- 116 Python tests and 17 JS scripts passed. Both isolated model smoke modes passed. Other platform and full dependency gates open.

## Guardian 20.0 — boot-bound IPC, bounded batching, personal topic policy
See reports/V20_ACCEPTANCE.md.

## Guardian 19.0 — search efficiency and runtime security
See current acceptance report for scope and unresolved gates.

## Guardian 18.0 — Unicode 17 data integration
Pinned NFD and official confusables data added; ICU fallback retained. See Unicode provenance and test evidence.

# Guardian 16.0 — shared search protection
Shared bounded matcher, stronger decoding and explicit submission guard, privacy regression fixed. See reports/V16_SHARED_SEARCH_SECURITY.md.

# V15 — security hardening and memory-only static canonical decoding
See reports/V15_SECURITY_AND_ACCEPTANCE.md.

# V14 — Basar-inspired local hardening

Device-bound browser verifier; privacy-first explicit search; expanded mirror adapters; visible-first scheduling; bounded panoramic crops; Swift/Kotlin parity contracts and tests. Not native applications or production certification.

# V13 security candidate

- Linux kernel egress restriction, authenticated encrypted IPC, strict publisher refetch prohibition, origin pinning, private config, legacy pickle runtime disabled, bounded decoder output, reviewed offline install, partial SBOM, one-time model signing, incremental security evidence.
- Remaining acceptance: live browser, OS/native filesystem worker isolation, full CVE scan, complete wheel locks, real-device accuracy/UX, cross-platform enforcement.

# Guardian 12.0

- Bounded local long-video silent export and digest-gated local player; actual model smoke test.
- Session exact-frame cache, bounded transient retries, stricter unsupported raster surfaces.
- Separate downgrade reflection gate, authenticated readiness test, interactive launchers.
- See `reports/V12_RELEASE_ACCEPTANCE.md` for unimplemented and untested release gates.

## 9.0 — Locked local search policy
- Preserved owner PDF and 2,348 records / 919 distinct terms. Fixed YouTube Shorts target.
- Local portable lazy JS matcher, capture on search submission, DNR literal rules, URL fallback.
- Settings cannot disable or overwrite mandatory policy. Added integrity audit, cross-platform contract and tests.
- No native ports or live deployment claimed.

# 7.0-alpha.1
- Explicit local-ai and limited rules-only profiles; authenticated capabilities and non-overwriting local config initializer.
- Bounded exact-request Singleflight for text and images; pure policy contract with Python/JS parity fixtures.
- Chrome seed DNR navigation gate; DOM forged-marker repair; no installed-extension/pre-render proof.
- Local readiness inspection, cost calculator and multiplatform architecture roadmap. No native ports or model weights included.

# 6.0-alpha.1
- Offline-first broker, explicit publisher refetch, local blob/cache acquisition, no referrer/credentials on broker media requests.
- Python network audit guard + optional systemd egress restrictions (OS enforcement not tested).
- Visual model manifest and signed activation, verified wheel extraction tool, real model smoke-test entry point.
- Legacy temporal HTTP endpoint now requires canonical re-encode and reinspection, rather than returning original bytes.
- Privacy and trust regression tests; no real model weights or full production validation.

# 5.0-alpha.1
- Browser integration for bounded canonical WebM video and canonical WAV audio; real codec tests and offline DOM mock tests.
- Optional reviewed local acoustic classifier adapter and speech/visual conjunction; no acoustic weights supplied.
- Strict semantic evidence by default, contextual OCR, exact duplicate-frame reuse, bounded memory cache and metrics.
- Pinned candidate model preparation and signed inventories with monotonic sequence, reviewed SQLite rule catalog, independent verification/evaluation commands.
- Separate platform adapters with X article fallback, deferred extraction and policy revision propagation. No production or live site claim.

# 4.0-alpha.1
- Temporal file/API decoding and full-frame bounded APNG scan; no browser video release.
- Optional offline NLI and Whisper adapters; no weights bundled or tested.
- Offline Ed25519 rules activation, runtime health, HMAC cache keys.
- 18 tests with actual codecs/crypto/OCR and explicitly fake inference.

# 3.0-alpha.1
- أساس v2.1، إضافة Chrome 0.3.0. منع سماح الصور حسب الحجم أو URL أو OCR وحده، وإخراج PNG ثابت مطابق للمدخل canonical، مع رفض animation وعدم دعم الفيديو والصوت بدل السماح بعد إطار واحد.
- مسارات قرار مرتبطة بمراجعة العنصر، احتجاز CSS، طوابير ومهلات، إلغاء polling المتكرر، منع مسح كل حقول الكتابة وحذف مسوداتها. لا ضمان بصري شامل.
- قصر broker على loopback ومصادر CDN محددة؛ تقييد الخادم والتحقق من المدخلات؛ سجلات مجمعة في الذاكرة، feedback معطل؛ تحميل joblib اختياري موثوق فقط.
- فصل بعض قواعد الهوية والسياقات الملتبسة عن سياسة التصنيف، وإضافة فهرس طول للمطابقة التقريبية. لا ادعاء مراجعة القاموس بالكامل.
- اختبارات جديدة وقياس نصي محدود. تغييرات توافق مقصودة موثقة؛ لا إصدار إنتاجي.

## 8.0-alpha.1
- Rules-only launcher and default profile; no AI module initialization or media requests in normal runtime. Preserved model code, rules and future migration documentation.
- Explicit strict vs metadata media policy. Reduced DOM work on generic metadata pages; avoids duplicate startup scan and invalidates old tasks on policy changes.
- Configurable custom search redirection to one canonical YouTube video, sharing normalization/anti-obfuscation functions; local validation, bounded indexing, stale navigation protection; ordinary search rules also evaluated locally.
- New rules-only browser fixtures, search tests, microbenchmark and setup guide. No actual model or live/installed extension acceptance claimed.

## 10.0 hybrid integration candidate
- Bundle official user-supplied NudeNet 3.4.2 wheel and exact extracted 320n weight; no runtime wheel available here.
- Explicit local model provisioning/signatures, real neutral inference smoke runner, optional local AI selection in extension, capped CPU runtime configuration, optional silent canonical video, local animation route, preserved mandatory search policy.
- Real inference NOT RUN, no claim of production completeness.

## Guardian 11.0 — voluntary self-control
- Bundle and validate the four supplied runtime wheels; actual signed NudeNet inference on neutral image, GIF and short silent WebM passed. Synthetic latency recorded; accuracy not evaluated.
- Replace old SHA-only PIN with salted PBKDF2, recovery, serialized trusted options admin operations and retry delays. Optional stop workflow opens fixed Short, shows reminders, waits two minutes and requires owner authorization. No hidden persistence; normal owner recovery is documented.
- Add simplified local setup, explicit online dependency provisioning option, no auto-applied device policy. Previous locked search PDF/records and fixed destination preserved byte-for-byte.

## V21.0
- Opt-in 320n/640m verified dual model; existing default preserved. See V21_ACCEPTANCE.

## 22.0 — security and performance candidate
- Bounded stable file reads; exact pinned visual bytes reach ORT.
- Vectorized candidate preselection preserves upstream order and NMS.
- IPC V2 code refactor, bounded timestamps and responses.
- Remaining dependency and installed-device gates explicitly open.

## 23.0 — targeted trust-boundary hardening
Strict JSON, stable configuration snapshots, bounded IPC response streaming, safe server exception handling. See V23 acceptance.
