# Guardian 27 / Basar 1.5.15 recovered — Hardening Rev B
Date: 2026-12-07. **Engineering candidate; NOT final production approval.**
Baseline: the local Rev A trees, with the recovered Basar lineage (not the missing original 1.5.15). No GitHub action. No policy changes.

## New changes actually implemented
- Guardian `evidence.py`: cache accounting includes a conservative fixed 320-byte estimate per entry, consistently on insert, overwrite, eviction, expiry-on-access and clear. This is an accounting estimate, not a hard whole-process RSS bound or secure erasure. HMAC input is byte-identical to prior construction; incremental update avoids allocating an additional full-size concatenation. Deserialize immutable cached JSON outside lock to shorten lock hold time; correctness tested; no measured device-speed claim.
- Guardian `tests/test_v5.py`: original expiry/entry-count fixture now uses 1024-byte rather than 512-byte budget to permit two entries under new accounting. No original behavior assertion removed. `tests/test_rev_b_cache.py` adds four cases (key equivalence, small-entry overhead, overwrite/expiry/clear, concurrent accounting).
- Basar `Extension/Resources/domain_candidate.js`: explicit elapsed-time check across stream read and verified parse before publishing index. A synchronous parse can postpone timer delivery; stale load is no longer accepted merely because timer has not run. Does not preempt parsing, which remains a UX measurement item. `Tests/domain-candidate.test.cjs` adds regression of late verified load with delayed timer and successful retry. Domain expansion remains opt-in; no list or activation policy change.
- `tools/pair_preflight_rev_b.py` in Guardian and identical `reference/pair_preflight_rev_b.py` in Basar: read-only paired SHA-256/size/registration verification. Original ten exact user uploads were compared directly to both trees; LiteRT matches pinned digest; five shared scripts match in Guardian, Basar runtime and Basar reference. Both register shared scripts document_start/all_frames. Guardian has 400 main and 400 sub-frame locked DNR rules registered and enabled in manifest, not proof of installed-browser acceptance. 2348 source records / 919 distinct terms and fixed redirect unchanged. Expanded domain rules still disabled by default.

## New evidence actually run
- Guardian Python first run: 140 tests, one error in real server startup. Logs retained. External Python startup hook emitted unrelated warmup failure; clean rerun disabled only that environment hook, with offline dependency overlay (not product protection). Clean run 140/140, 25.927 s. Existing tests sometimes report model unavailable in rules-only fixtures; passing test suite is not model approval.
- Guardian JS: 20/20 scripts exit 0, including mocked USER CSS broker; not an installed-browser test.
- Basar Node: first baseline 49/49; after change 50/50, 3.029 s. New regression passed. Not Xcode/iPhone.
- Paired preflight initially failed because the verifier looked for redirect literal in wrong source file (`search_routes.js` instead of generated `locked_search_data.js`); corrected verifier only, no policy change. Final check passed: 10/10 each vs user uploads, 5/5 shared, LiteRT match, 800 registered rules. Logs retained.
- Rev A prior evidence remains historical: Chromium DOM fixtures, audio diagnostics under restricted egress on Linux, replay and pause checks, model hashes. No new model accuracy, real device, or CVE scan was performed in Rev B.

## Original Claude review — current reconciliation
| Item | Guardian | Basar | Remaining release gate |
|---|---|---|---|
| F1 DOM | PARTIAL | PARTIAL | complete original matrix, closed/nested roots, bidi/cross-block, real browser first paint and privacy checks |
| F2 shadow search | PARTIAL | PARTIAL | actual installed closed-root API, trusted events/navigation and platform constraints |
| F3 frames | PARTIAL | PARTIAL | real DNR admission, nested/blank/cross-origin frame and race tests; Safari compatibility |
| F4 LEET/normalization | PARTIAL | PARTIAL | historical 278/282; full false-positive/multilingual evaluation and numeric misses, no silent policy changes |
| F5 shared text engine | PARTIAL | PARTIAL | full factory/long-text parity, comprehensive differential and private/public boundaries |
| F6 Unicode/memory | PARTIAL | PARTIAL | physical multi-frame memory/performance, equivalence before any further pruning |
| F7 CSS | PARTIAL | PARTIAL | installed USER CSS, permission and prepaint; real scheduling bounds |
| F8 local server | PARTIAL | PARTIAL / Python N/A | 32-concurrent real encrypted load, retry/keep-alive acceptance; Basar native/worker backpressure |
| F9 text filter | PARTIAL | PARTIAL / Python N/A | long-document false-positive/negative calibration and thresholds, independent tests |
| F10 IPC/cache/security | PARTIAL (new cache accounting PASS) | PARTIAL (domain deadline regression PASS) | full versioned key-derivation migration if justified, cache retention and native isolation, SBOM/CVE, network traces, platform checks |

## Model and release status
All ten original audio assets and LiteRT present with verified local bytes. Guardian has optional authenticated Whisper adapter and diagnostic Silero/YAMNet; Basar C++/Swift bridge remains reference/development candidate, not production target. Redundant weights are alternatives, Core ML is Apple-specific, LiteRT wheel is Linux-specific. No specialized independently calibrated acoustic classifier; generic YAMNet/VAD/speech cannot approve non-silent audio alone. No full live/DRM inspection or platform-unsupported capture. Domain corpus source/license and activation tests incomplete. No Xcode or real iPhone, no real installed-browser acceptance, no full native sandbox or dependency audit, no platform end-to-end latency/battery/thermal acceptance. No guarantee of zero UX effect or perfect filtering. Do not activate experimental models or policy without appropriate acceptance.
Existing owner-selected mandatory search and personal topic rules preserved; identity is not classified as pornography. Internal optional pause preserved (not OS uninstall prevention). Authorized recovery and removal remain legitimate. No raw user data or external inference. No remote mutation.

## Reproduce
Use the reviewed offline dependency environment; Guardian `python -m unittest discover -s tests`, each `node tests/test_*.js` script individually; Basar source project `node --test Tests/*.test.cjs`. Pair preflight: `python <guardian>/tools/pair_preflight_rev_b.py <guardian-root> <basar-root> --originals <originals-directory>` (optional originals argument; required to compare against uploads). The source trees include the original Claude report, full independent audit prompt, Rev A history and Rev B logs. The release archive SHA-256 is separate from publisher authenticity.
