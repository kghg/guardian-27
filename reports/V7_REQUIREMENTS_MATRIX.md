# Specification 6.0 — section-level implementation/verification status

P0 safety/security/build; P1 quality/performance/coverage; P2 capabilities conditional on evidence. This matrix tracks all 43 sections; PARTIAL does not mean every subrequirement was implemented. 7.0 supplement: explicit profiles, authenticated capabilities, bounded Singleflight, DNR navigation gate, pure portable policy and marker repair. See V7_AUDIT.md and actual source, VALIDATION.md and V7_VERIFICATION.json. No production gates inferred from mock tests.

|Section|Priority|Status|Implemented evidence / outstanding|
|---|---|---|---|
|01|P0|PARTIAL|Full current source archive; no production acceptance.|
|02|P0|PARTIAL|Original archives untouched; no external deployment. No fully isolated codec sandbox.|
|03|P0|PARTIAL|Prior audit retained; new defects in V6_AUDIT; legacy differential baseline; full per-subrequirement RTM incomplete.|
|04|P0|PARTIAL|THREAT_MODEL.md STRIDE; threat tests subset, no full independent review.|
|05|P0|PARTIAL|Local modular broker, extraction, rule/model/media, fuse, enforcement, metrics. No full content graph.|
|06|P1|PARTIAL|Legacy Unicode normalization and indexed fuzzy rules; no full UTS39/adversarial multilingual evaluation.|
|07|P1|PARTIAL|LocalNLI, pinned candidate and strict default; actual weights, accuracy/calibration and language coverage missing.|
|08|P1|PARTIAL|SQLite rule_catalog with provenance/review/export; signed activation; scoped/custom/exception runtime and full dictionary review open.|
|09|P0|PARTIAL|URL parser and bounded CDN; post-navigation, 49 packaged DNR navigation rules; installed DNR NOT RUN; no full redirect/PSL coverage.|
|10|P1|PARTIAL|Canonical PNG/APNG/WebM/WAV, full decoded-frame contract, OCR, STT/acoustic adapter. Models missing, supported duration/format limited, live/DRM unsupported.|
|11|P0|PARTIAL|Explicit decisions, evidence.fuse conjunction, hold-on-unknown; portable Python/JS policy contracts; no calibrated multi-label taxonomy and full central policy.|
|12|P0|PARTIAL|CSS, revision, exact output source, pause/mute; offline DOM Mock passes; no pre-render/audio proof.|
|13|P1|PARTIAL|adapters.js, X article fallback, six contracts and two offline fixtures; real platforms blocked.|
|14|P1|PARTIAL|Bounded queues, deferred extraction, exact duplicate frames, cache/metrics; no complete worker isolation/Profiler.|
|15|P1|PARTIAL|SLO file and rules-only microbenchmark; actual model/device goals unverified.|
|16|P0|PARTIAL|Signed visual manifest; Python audit guard; optional systemd egress restriction; default no publisher refetch. No native-code/OS enforcement or installed-extension packet capture, CVE/SBOM/RBAC incomplete.|
|17|P0|PARTIAL|Unknown on failure; policy_id invalidation, heartbeat; no complete fault recovery/health state.|
|18|P1|PARTIAL|Options and health, catalog CLI; complete admin roles, review/accessibility UX not implemented.|
|19|P1|PARTIAL|Safe fixtures and independent local evaluation runner; no labeled reference dataset supplied.|
|20|P0|PARTIAL|93 historical cases, server suite, 10+18+17+5 unit/regression tests, broker network contract, 6 adapter assertions, 2 DOM fixtures; real model/device, full fuzz/soak missing.|
|21|P1|PARTIAL|Aggregate evaluator, Wilson recall intervals, raw timing samples; no true accuracy or joint baseline.|
|22|P0|PARTIAL|Incremental v4→v5 source and documented open work.|
|23|P1|PARTIAL|Source, commands, syntax tests, version, changelog; transitive lock and CI not complete.|
|24|P0|PARTIAL|Source ZIP with docs/tests/tools; no weights, external setup required.|
|25|P0|PARTIAL|V6_RELEASE_ACCEPTANCE.md; G5/G4 not run.|
|26|P0|PARTIAL|Delivery notes and limitations, no unverified metrics.|
|27|P0|PARTIAL|Safety principles respected as design goals; not proven across all paths.|
|28|P1|PARTIAL|Pinned candidates, local wheel extraction and actual adapter contracts; no comparative/Ablation real model evidence.|
|29|P1|PARTIAL|Bounded near-view priority, four queues, resource limits; adaptive cross-tab budgets and thermal evidence missing.|
|30|P0|PARTIAL|Visual/speech/acoustic conjunction; no full content graph and exposure capture.|
|31|P1|PARTIAL|Review catalog, signed releases and monotonic sequences; no measured drift/holdout cycle.|
|32|P1|PARTIAL|Platform fallback marker, health epochs and restart; no full automatic recovery proof.|
|33|P1|PARTIAL|Historical/differential microbenchmark, real codecs and fixture tests; no mutation or real accuracy study.|
|34|P0|PARTIAL|Checkpoints and explicit gate statuses; no all-requirement acceptance.|
|35|P1|NOT RUN|Near-zero UX not proven. Only microbenchmark and offline DOM contract.|
|36|P0|PARTIAL|Revision and stale-result tests, fuse and policy isolation; no complete state-machine proof.|
|37|P1|PARTIAL|Bounded 2ms extraction slices, near priority; bounded exact Singleflight on text/image; no actual frame P99, in-flight cancellation or video coalescing.|
|38|P1|PARTIAL|Offline model loading, signed visual trust validation, local inference smoke tool; no cold-start readiness/energy study.|
|39|P0|PARTIAL|HMAC instance-keyed bounded cache with expiry; exact frame dedup; full evidence/decision separation and isolation audits open.|
|40|P1|PARTIAL|DOM tests for image/video and revision; evaluator availability; actual user availability and accessibility missing.|
|41|P1|NOT RUN|No joint real-device noninferiority/equivalence.|
|42|P0|PARTIAL|Replay/tamper tests and bounded state; no long soak or atomic whole-release crash test.|
|43|P0|PARTIAL|Simple in-process modules and single matrix; no complete G5++ value/evidence validation.|
