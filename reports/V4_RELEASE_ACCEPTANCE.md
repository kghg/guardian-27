# Guardian 4.0-alpha.1 — Partial implementation
|Gate|Status|Evidence / blocker|
|---|---|---|
|G1|PARTIAL|Python compile, JS syntax, local tests pass. Chrome extension installation/real inference not verified.|
|G2|PARTIAL|93 historical rule cases, server, 10 previous regression tests; site behavior not verified.|
|G3|PARTIAL|Full decoded-frame contract, unknown on limits, no audio clearance. Test-double inference; browser rendering and decoder equivalence unverified.|
|G4|NOT RUN|No NudeNet/NLI/STT weights or independent labeled dataset.|
|G5|NOT RUN|Only synthetic rule microbenchmark; no end-to-end performance.|
|G5+|NOT RUN|No supported-device UX measurements.|
|G5++|PARTIAL|Deadline, frame budget, signed replay, revisions and existing bounded queues; no full joint SLO/soak/real playback.|
|G6|PARTIAL|Ed25519 signature/tamper/replay tests; local-only optional adapters. No complete dependency audit, sandbox or security audit.|
|G7|PARTIAL|Temporal API and APNG implemented; Reddit/X real coverage, video playback, audio classification not verified.|
|G8|PARTIAL|18 new + 10 prior regressions + 93 historical + server suite; documented open requirements.|
|G9|PASS if final archive verified|ZIP test and clean extraction performed in delivery step.|

No release is production-ready. Existing CSS markers can be modified by hostile pages, browser pre-render and audio gates not proven, model failures restrict media; safe content availability is unmeasured. No guarantee of near-zero perceptible impact.
