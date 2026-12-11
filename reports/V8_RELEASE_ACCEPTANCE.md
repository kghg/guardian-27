# Guardian 8.0-alpha.1 — Rules-Only — Partial Implementation

|Gate|State|Evidence and limitation|
|---|---|---|
|G1|PARTIAL|Python rules-only without site packages and JS syntax pass; actual Chrome installation/desktop platforms not verified.|
|G2|PARTIAL|Historical regression, local server, custom search matcher/routes/broker and rules browser fixtures pass; actual sites not verified.|
|G3|PARTIAL|Strict fixture gate; no media requests; post-navigation search redirect and native domain rules. Metadata mode intentionally does not verify media. No zero-exposure guarantee.|
|G4|NOT RUN|No independent real-world rule dataset; AI is outside current runtime. No measured Recall/Precision.|
|G5|PARTIAL|Microbenchmarks and local fixtures pass; full browser/device UX and soak not measured.|
|G5+|NOT RUN|No near-zero perceptible impact evidence.|
|G5++|PARTIAL|Bounded custom matcher, local validation, stale navigation and no media work under rules modes; no full joint SLO.|
|G6|PARTIAL|Authenticated loopback tests, no AI imports, no query embedded in destination, privacy broker; no installed extension packet capture, complete security review or OS egress isolation.|
|G7|PARTIAL|Desktop Chrome source only; Reddit/X local fixtures; known search routes contract; no installed extension/live platforms/phone ports.|
|G8|PARTIAL|Verification and benchmarks attached; previous requirement matrix retained, user scope change documented.|
|G9|PASS|Source archive integrity and clean extraction checked.|

V8 reduces the active scope intentionally at owner's request: rules-only operation, future AI sources retained. This is not a claim all 43 requirements of master prompt are achieved or all anti-obfuscation possible. User list and target video not supplied; configurable empty seed is deliberate. No Codex or other development-agent dependency.
