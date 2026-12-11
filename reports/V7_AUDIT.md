# 7.0-alpha.1 engineering increment
Baseline: original 6.0 ZIP extracted unchanged; baseline verification in V7_BASELINE.json. No external deployment. No new models or native platform ports.

|ID|Issue|Implemented|Evidence|Remaining|
|---|---|---|---|---|
|V7-01|No explicit mode without AI|profiles.py + runtime + local initializer + capabilities|test_v7, test_server|Rules-only has limited coverage and hides unresolved media; no automatic downgrade|
|V7-02|Duplicate simultaneous work|Bounded exact Singleflight text/image; cache-hit fast path|test_v7 threading, API regression|No cancellation of executing classifier or video coalescing; unique requests incur overhead|
|V7-03|Known domain checks post-navigation|49 seed-derived static Chrome DNR rules and serialized enable reconciliation|generator reproducibility and syntax|No installed extension DNR proof, no dynamic signed-rule synchronization|
|V7-04|Page can forge DOM presentation indicators|Observer repairs forged markers by checking private state and exact content signature|two Chromium offline fixtures|No atomic isolation, no guarantee against hostile page or transient paint|
|V7-05|Future ports no stable pure decision contract|portable_policy.py used by evidence.fuse; JS reference same vectors|Python + Node nine vectors|No native Android/iOS/Safari/TV builds; shared rules/inference extraction still pending|
|V7-06|Unknown startup/config requirements|tools/init_config.py (exclusive creation), tools/preflight.py, requirements-rules.txt|no-overwrite test, Python -S rules mode|Model authorization may update trust state; full AI dependencies not installed|
|V7-07|Unclear cost|tools/cost.py, docs/OPERATING_COST.md|unit calculation|No measured energy or actual cloud cost|

NudeNet download attempted via official wheel URL (curl DNS failure and alternate download failure), no wheels/weights. Existing NLP/STT/acoustic adapters remain incomplete in real model coverage. No real-device, live sites, model accuracy, OS-level egress or installed DNR test. Real performance/UX gates NOT RUN. V7_API_BENCHMARK.json is rules-only compatibility in-process microbenchmark, not device or browser performance. Initial tests added for rules-only had a quoting error; corrected and rerun. No suppressed failing acceptance cases. All prior limits remain except explicitly described changes.

A late full run exposed nondeterministic duration in the legacy synthetic sine-wave video fixture (`audio duration` rejection). The failed output is retained in V7_VERIFICATION_FAILED_RUN.json. The fixture now sets the sine duration to the known video length; the production duration guard and expected allow/unknown assertions were not weakened. Re-run below.
