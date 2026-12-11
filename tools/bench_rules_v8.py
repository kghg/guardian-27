"""Neutral in-process microbenchmark; not installed-browser or protection-accuracy evidence."""
import time,sys,json,statistics,platform
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from guardian import Guardian,DEFAULT_CONFIG
from search_redirect import RedirectRules

def run(fn,seq):
 for x in seq[:30]:fn(x)
 samples=[]
 for x in seq:
  t=time.perf_counter_ns();fn(x);samples.append((time.perf_counter_ns()-t)/1e6)
 a=sorted(samples);return {'n':len(a),'p50_ms':statistics.median(a),'p95_ms':a[int(.95*(len(a)-1))],'p99_ms':a[int(.99*(len(a)-1))],'max_ms':max(a),'samples_ms':samples}
texts=['neutral weather forecast','science article on water','كيف اتعلم البرمجة','a recipe for bread','a dog in a garden','train timetable information']
g=Guardian(dict(DEFAULT_CONFIG,protection_profile='rules-only',blocklist='blocklist.example.txt'))
seq=[texts[i%len(texts)] for i in range(400)]
matcher=RedirectRules(['neutral sentinel','كلمة محايدة','markername']+[f'fixture marker {i:03d}' for i in range(253)])
queries=['neutral sentinel','n3utral sentinel','neutal sentinel','weather forecast','كيف اتعلم البرمجة','unrelated ordinary search','n e u t r a l sentinel','كلمة محايدة']
print(json.dumps({'environment':{'python':sys.version,'platform':platform.platform()},'direct':run(lambda s:g.check_text(s,'post'),seq),'cached_repeat':run(lambda s:g.check_api_text(s,'post'),seq),'cached_unique':run(lambda s:g.check_api_text(s,'post'),[f'{texts[i%len(texts)]} fixture {i}' for i in range(400)]),'redirect_256_terms':run(matcher.matches,[queries[i%len(queries)] for i in range(400)])},indent=2))
