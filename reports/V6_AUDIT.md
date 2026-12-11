# V6 delta audit — 2026-12-05
Baseline: guardian-5.0-alpha.1 source archive, unchanged.

| ID | Finding | Fix | Verification |
|---|---|---|---|
| P-01 | Default extension fetch contacted publisher CDN again | Explicit `publisherRefetch:false`, exact allowed HTTPS hosts only when enabled, omit credentials/referrer, no redirects | Node VM broker contract; not installed-extension network capture |
| P-02 | Python runtime relied on model offline flags only | Audit hook for Python socket/DNS operations; opt-in systemd egress profile | subprocess socket test, including working loopback; native/OS enforcement NOT RUN |
| P-03 | NudeNet runtime loaded unsigned default weight | explicit local 320n model path, verified inventory, signature and monotonic sequence by default; checked wheel extractor | synthetic wheel, missing-model smoke; actual wheel and inference NOT RUN |
| P-04 | Old /check/temporal endpoint could return original bytes | route to canonical video path, inspect actual output; update stronger regression assertion | v4/v5 real FFmpeg and mock visual tests |
| P-05 | Lack of separate real-model readiness report | smoke_models.py on neutral inputs, NOT RUN for unavailable models | missing-model test |
| P-06 | No local acquisition attempt for cache/blob | bounded data/blob and cache-only same-origin read without controlled service worker; otherwise optional publisher mode | syntax and existing offline DOM fixtures; cache/blob actual browser path NOT RUN |

PyPI official metadata verified 2026-12-05: https://pypi.org/project/nudenet/3.4.2/ confirms bundled 320n, version, published wheel 10.6 MB and SHA-256 identical to manifest. `pip download --no-deps nudenet==3.4.2` returned no available version in this environment; direct binary download failed. No actual weight available. No network capture or real-model performance data. Privacy improvements are intentionally conservative, affecting media availability; no production release approval. All other V5 limitations persist unless listed here.
