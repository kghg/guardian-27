"""Neutral microbenchmark: rule-only compatibility mode, not real inference/browser SLO."""
import sys,time,json,statistics,contextlib,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from guardian import Guardian,DEFAULT_CONFIG
with contextlib.redirect_stdout(io.StringIO()):g=Guardian(dict(DEFAULT_CONFIG,semantic_required=False,blocklist='blocklist.example.txt'))
texts=['neutral weather forecast','science article on water','كيف اتعلم البرمجة','a recipe for bread','a dog in a garden','train timetable information']
def run(fn,seq):
    vals=[]
    for t in seq:
        st=time.perf_counter_ns();fn(t,'post');vals.append((time.perf_counter_ns()-st)/1e6)
    v=sorted(vals);return dict(n=len(v),p50_ms=statistics.median(v),p95_ms=v[int(.95*(len(v)-1))],p99_ms=v[int(.99*(len(v)-1))],max_ms=max(v),samples_ms=vals)
seq=[texts[i%len(texts)] for i in range(400)]
for t in texts:g.check_text(t,'post')
base=run(g.check_text,seq);g.decisions.clear();repeat=run(g.check_api_text,seq);g.decisions.clear();unique=run(g.check_api_text,[f'{texts[i%len(texts)]} fixture {i}' for i in range(400)])
print(json.dumps(dict(mode='rules-only compatibility; no models; in-process, not HTTP',direct=base,cached_repeat=repeat,cached_unique=unique),indent=2))
