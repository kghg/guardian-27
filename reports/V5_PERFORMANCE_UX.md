# Performance & UX evidence — incomplete

Actual same-process rule-only compatibility microbenchmark (Python 3.13.5 Linux, 400 calls per scenario). Repeated input cache and unique input are intentionally separate. No network, no model, no rendering.

|Path|N|P50 ms|P95 ms|P99 ms|
|---|---:|---:|---:|---:|
|direct|400|0.3487|0.5590|0.5911|
|cached_repeat|400|0.0052|0.0067|0.3078|
|cached_unique|400|0.4934|0.5719|0.8149|

Raw samples in V5_API_BENCHMARK.json. Not evidence of real page performance or classifier improvement. Section 35.4 budgets remain unchanged in performance-budgets.json. Actual browser LCP/INP, frame tails, CPU, RAM, battery, heat, cold/warm, safe availability and joint gate: NOT RUN. See VALIDATION.md.
