# Benchmark — text only
Same legacy filter profile identity=True, same 6 benign short inputs repeated, 30 warm-ups, 400 calls per version, Python 3.13.5 in this Linux container, sequential runs. No browser/UI/network/energy/model. Raw samples in text-before.json/text-after.json. No statistical equivalence claim, no repeated randomized trials. P95 goal 5 ms for reference text path met in this narrow test only. Original baseline and new policy differ; legacy profile used to compare indexing rather than conflate policy changes. G5/G5+ remain NOT RUN.

|Metric|Before ms|After ms|Change|
|---|---:|---:|---:|
|p50_ms|0.4897|0.4589|-6.3%|
|p95_ms|0.9998|0.8375|-16.2%|
|p99_ms|1.8408|1.0721|-41.8%|
|max_ms|3.4505|1.4285|-58.6%|
