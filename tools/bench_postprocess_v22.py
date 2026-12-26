"""Synthetic score-tensor microbenchmark, not real-image accuracy or E2E speed."""
import json
import sys
from pathlib import Path
from time import perf_counter_ns
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from media_scan import postprocess_candidates
from runtime_privacy import private_ort
private_ort()
from nudenet.nudenet import _postprocess

rng = np.random.default_rng(20261206)
rows = []
for side, count in [(320, 2100), (640, 8400)]:
    geometry = (0, 0, 1., 1., side, side, side, side)
    for hits in (0, 16, 100):
        x = rng.uniform(0, .19, (1, 22, count)).astype(np.float32)
        x[:, :4, :] *= side
        for i in range(hits):
            x[0, 4 + i % 18, i] = .8
        assert _postprocess([x], *geometry) == postprocess_candidates(x, *geometry)
        result = {'resolution': side, 'candidate_columns': hits, 'iterations': 50}
        for name, fn in [('old', lambda: _postprocess([x], *geometry)), ('new', lambda: postprocess_candidates(x, *geometry))]:
            samples = []
            for _ in range(50):
                start = perf_counter_ns(); fn(); samples.append((perf_counter_ns()-start)/1e6)
            result[name] = {'median_ms': float(np.median(samples)), 'p95_ms': float(np.percentile(samples,95))}
        rows.append(result)
print(json.dumps({'scope':'synthetic postprocessing only; exact candidate outputs compared; not inference or E2E','results':rows}, indent=2))
