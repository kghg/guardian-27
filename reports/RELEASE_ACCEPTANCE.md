# Release acceptance — 3.0-alpha.1: PARTIAL IMPLEMENTATION
| Gate | State | Evidence / blocker |
|---|---|---|
| G1 | PARTIAL | Python tests, JS syntax; actual extension load not verified (Chromium worker absent headless, headed attempt timed out). |
| G2 | PARTIAL | Legacy rule suite 93/93 in explicit compatibility profile; new tests 10/10. Safe video/audio and arbitrary sites not preserved; deliberate restrictive fallback. |
| G3 | PARTIAL | Fixed known implicit allows; visual/audio leak and policy change not verified. |
| G4 | NOT RUN | NudeNet absent, no labeled representative dataset, no independent semantic model benchmark. |
| G5 | NOT RUN | Text microbenchmark only, not full browser UX. |
| G5+ | NOT RUN | No joint LCP/INP/FPS/energy/safe-content availability. |
| G5++ | PARTIAL | Some revisions/limits/feedback/privacy tests; no real lifecycle, soak, tail/energy, full cache or joint evidence. |
| G6 | PARTIAL | Local broker and HTTP tests; no dependency scan, real admin, full security review. |
| G7 | PARTIAL | Reddit/X selectors and static CSS, no real site tests; animation/video/audio unsupported. |
| G8 | PARTIAL | Reproducible test commands and evidence; remaining RTM gaps. |
| G9 | PASS | Release archive created and extracted with path/CRC verification at packaging. |

Do not deploy as production or claim near-zero perceptible impact. G9 validates archive only, not clean dependency installation. All numbers are measurements of stated narrow test scenarios.
