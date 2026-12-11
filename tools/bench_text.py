"""Synthetic neutral corpus, same Filter legacy profile for before/after; no real accuracy claim."""
import argparse, json, os, statistics, sys, time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--runs',type=int,default=400);a=p.parse_args();sys.path.insert(0,str(Path(a.root).resolve()));os.chdir(a.root)
from adult_filter import Filter
f=Filter.from_file('blocklist.example.txt',identity=True)
texts=['hello world','the weather is lovely today','كيف اتعلم البرمجة بلغة بايثون','the dog collar and leash','recipe for chocolate cake','neutral science article with a short description']
for _ in range(30):f.check(texts[_%len(texts)])
vals=[]
for i in range(a.runs):
 t=time.perf_counter_ns();f.check(texts[i%len(texts)]);vals.append((time.perf_counter_ns()-t)/1e6)
v=sorted(vals)
print(json.dumps({'n':len(v),'p50_ms':statistics.median(v),'p95_ms':v[int(.95*(len(v)-1))],'p99_ms':v[int(.99*(len(v)-1))],'max_ms':max(v),'samples_ms':vals}))
