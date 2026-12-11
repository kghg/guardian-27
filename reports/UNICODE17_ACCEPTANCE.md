# Unicode 17 — integration acceptance
New targeted results, not a new full security certification:
- Official security archive CRC OK; UCD CRC OK; internal version 17.0.0. 6565 official confusable mappings verified exactly in runtime.
- NFD: 20,034 official test rows, five assertions each (100,170).
- Guardian targeted Node tests 15/15, plus Python native regex route check 4595/4595; DNR admission in installed Chrome NOT RUN.
- Basar Node tests 31/31 including local NSFWJS inference and same normative normalization tests.
- Rebuild unicode17_runtime.json byte-for-byte from retained raw files and source digest manifest: PASS after fixing local builder variable shadowing.
- Warm local Node comparison: 3000 operations per version, same selected mixed corpus; P95 V17 0.049865 ms, V18 0.068272 ms; P99 0.141592/0.144306 ms. Not a comprehensive performance claim.
- All four shared runtime JS files identical across projects; no network calls added. Existing ICU path retained.
- No Xcode/iPhone, installed Chrome/Safari, full security suite or real site tests in this round. Previous evidence is historical. UTS39 internal skeleton only; no bidiSkeleton or complete UTS39 compliance; existing NFKC and regex paths partly depend on browser Unicode version. No independent publisher signature verification.
- No new media or anti-disable features in this revision. Prior unresolved gates remain.
