# Guardian 7.0-alpha.1 — Partial Implementation (not production-ready)

|Gate|State|Evidence / blockers|
|---|---|---|
|G1|PARTIAL|Python suites, rules-only without site-packages and JS syntax pass; clean extraction verified below; installed Chrome and actual model dependencies not verified.|
|G2|PARTIAL|Historical rule tests, HTTP, codec and browser offline contracts pass; live site functions not verified.|
|G3|PARTIAL|49 DNR seed rules generated; installed DNR NOT RUN. DOM marker repair verified after observer. Revision, canonical output, strict missing-model, fusion and failure tests; no real exposure proof.|
|G4|NOT RUN|No actual model weights or reference dataset.|
|G5|NOT RUN|Rule-only microbenchmark; real device, soak, CPU/RAM and energy absent.|
|G5+|NOT RUN|Near-zero perceptible impact not verified.|
|G5++|PARTIAL|Bounded Singleflight, portable policy vectors, cache/revisions/frame checks and evidence; no joint SLO, cold-start, long soak or complete value gate.|
|G6|PARTIAL|Signed visual model workflow, Python network guard, broker no-refetch contract, local HTTP; no installed-extension packet capture, actual OS egress isolation, complete security review, CVE/lock or sandbox.|
|G7|PARTIAL|Adapter/DOM fixtures, bounded canonical media; real Reddit/X/model inference unverified; unsupported surfaces documented.|
|G8|PARTIAL|Reproducible tests, docs and section matrix; full requirements traceability and independent validation open.|
|G9|PASS|Source ZIP integrity checked at packaging; external model/runtime setup required.|

No production gate inferred from mocked model decisions. The build source is complete for this version; the specification is not fully implemented or verified. Use only in authorized test environment.
