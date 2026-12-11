# Guardian 27 / Basar 1.5.15 recovered — hardening revision A
Date: 2026-12-07. Scoped candidate, NOT production approval.
Original projects, baseline policy lists, owner recovery and prior evidence are preserved. No GitHub action.
This is a new revision of the recovered candidate, not a claim of identity with the missing original Basar 1.5.15.

## Reverified inputs and active paths
- All ten audio assets were SHA-256 compared against the actual uploaded originals and against both project copies. 10/10 matched in both. These are local integrity checks; external origin for Silero ONNX and the source archive remains open.
- LiteRT 2.4.1 CPython 3.13 Linux x86_64 SHA-256 2cc6f0f2bb17e45c169c074d9e20a76b2c9f537ac3c865a995ef169a711d45b8, now staged privately in Guardian as well as Basar reference. Do not treat it as an iOS runtime or install globally. Complete dependency lock and CVE audit remain open.
- Guardian Whisper is optional, requires verified executable/model signatures; existing ONNX VAD and YAMNet are diagnostics. Basar C++/Swift bridge is a development reference; native production target linking, capture, Core ML, and real Xcode/iPhone tests are not complete. No native audio activation was forced.
- No independently calibrated specialized adult acoustic classifier; non-silent audio must not be allowed solely on speech/VAD/YAMNet. No live-stream/DRM circumvention.
- All 5 shared search JS files are byte identical across Guardian, Basar runtime and Basar reference. Locked search data retains 2,348 source records / 919 distinct terms, fixed URL https://www.youtube.com/shorts/HLHFiUS-UGM. Data file and locked matcher unchanged. Optional editable terms are separate.
- Guardian mandatory DNR main/sub-frame rules enabled; candidate expanded domain list disabled pending licensing, false-positive and installed-browser acceptance. Basar mandatory content scripts document_start/all_frames; expanded domain lookup still opt-in.
- Guardian internal disable flow: five-minute review, fixed video, reflection and password or authorized recovery, five-minute optional pause, monotonic/session validation and expiry. Regression passed. Basar internal flow uses SearchRedirect.swift + App/Basar.swift; 300-second review and 300-second pause, password and wall/uptime validation. Swift inspection only, no physical iPhone runtime test. Basar does not have Guardian's in-app recovery code. Owner-authorized removal/OS settings remain possible. The fixed mandatory search path is separate and remains active during supported optional pause.

## New code and tests
- F1: In both personal_topic.js copies and Basar reference, rescan the same enclosing text-group for mutations, including removals and edits to adjacent siblings. Coalesce in existing bounded queue; root-level block insertions inspected independently. Keep excluded private form values out. Handle direct shadow text edits. Before repair three mutation fixtures stayed ready; after repair 7/7 in each project pass (3 corrected cases, open shadow text, private input, neutral control, public-scope transition). Test harness is Chromium DOM, NOT an installed extension or first-paint guarantee.
- F10: added actual authenticated nonce saturation (8,192), expiry and wall rollback regression. Both pass. IPC v2 derivation unchanged; HKDF migration must be explicitly versioned and tested against existing endpoints.
- Guardian local diagnostic benchmark with seccomp (socket creation EPERM): 10 warm 1-second synthetic tone samples, YAMNet median 3.729 ms/max 4.023 ms, Silero median 4.155 ms/max 4.806 ms. Load 36.241/82.831 ms. Combined process peak RSS 289728 KiB includes runtime and dependencies; not isolated per-model memory. Not a real-device benchmark, accuracy result, or active audio protection.
- Basar node 49/49, Guardian JS scripts 20/20, Python 136/136 clean rerun. Initial Python rerun had 2 server-start errors with unrelated environment startup hook; original failed logs retained, clean rerun disabled only that environment hook, not protections. No original test removed.
- Source integrity inventories updated only for changed/new entries; not publisher signatures.

## Claude F1-F10 reconciliation
F1 PARTIAL: new dynamic-group fix; open roots/public attributes/forms tested, privacy exclusions kept. Full original 18-case matrix, closed root installed runtime, cross-block/bidi and first-paint remain open.
F2 PARTIAL: open-root search guard and feature-detected privileged API; actual closed root in installed Chrome/Safari unverified.
F3 PARTIAL: Guardian 400 main + 400 subframe rules enabled, Basar all_frames; installed DNR testMatchOutcome and platform navigation races NOT RUN.
F4 PARTIAL: historical 278/282 transformed corpus result; no changes to fixed policy. A separate current 337 ASCII single-term fixture yielded 331/337; six misses were all-digit strings. Do not indiscriminately reinterpret normal numeric searches without false-positive calibration.
F5 PARTIAL: shared long-text scanner and separate policy vocabularies; unified factory, full differential and private/public boundaries still require complete acceptance.
F6 PARTIAL: lossless Unicode packing and lazy skeleton loading retained, full-data coverage preserved; ten-frame physical RAM, CPU, energy and equivalent pruning not complete.
F7 PARTIAL: USER CSS candidate and bounded scheduling retained; actual installed extension origin and first paint not verified. New context rescans can increase work on large dynamic groups, needs real device P95/P99 profiling.
F8 PARTIAL: Guardian phased admission, bounded slots, header timeout and regression retained; full 32-concurrent encrypted production load, retries and keep-alive acceptance not complete. Basar bounded worker regression retained; Python server-specific recommendation not applicable to Basar.
F9 PARTIAL: Guardian fast path, fuzzy index, oversize failure, prior differential retained; long-page sliding-window calibration and thresholds open. Python-specific not applicable to Basar.
F10 PARTIAL: authenticated replay-budget and rollback regression now passed. HKDF version migration, cache overhead review, full dependency/native SBOM/CVE, OS/filesystem isolation, raw-content leakage traces and platform testing remain open.

## Release blockers
Full browser installation/device tests, Xcode typecheck/link/Apple Core ML, calibrated multilingual and acoustic models, verified video/live media capture and source binding, complete decoder isolation, source provenance/license review, native dependency lock/CVE audit, real device latency/memory/battery/thermal, full F1-F10 and penetration testing. Fail-closed behavior preserved, no claims of perfect coverage or zero UX impact.
Do not automatically enable candidates or replace a newer branch. Every change local, original files intact. Use the small exact-base patch when downloading large ZIPs is unreliable.
