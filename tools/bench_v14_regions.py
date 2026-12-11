"""Compare full-only inference with full+regional inference, synthetic neutral inputs only."""
import sys,json,time,statistics,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from media_scan import NudeNetDetector
from visual_regions import regions
root=Path(__file__).resolve().parents[1];d=NudeNetDetector(str(root/'models/visual/320n.onnx'))
rows=[]
for w,h in [(224,224),(400,100)]:
 y,x=np.indices((h,w));img=np.stack([x%256,y%256,(x+y)%256],axis=-1).astype(np.uint8)
 for f in (d.score,d.score_array):f(img)
 vals={'full_only':[],'full_and_regions':[]}
 for _ in range(15):
  for k,f in [('full_only',d.score),('full_and_regions',d.score_array)]:
   t=time.perf_counter();f(img);vals[k].append((time.perf_counter()-t)*1000)
 rows.append({'width':w,'height':h,'extra_regions':len(regions(w,h)),'runs_per_mode':15,'raw_ms':vals,'summary':{k:{'median':round(statistics.median(v),3),'p95':round(sorted(v)[math.ceil(len(v)*.95)-1],3)} for k,v in vals.items()}})
print(json.dumps({'scope':'inference only; no OCR/browser; not accuracy; Linux CPU; synthetic neutral','results':rows},indent=2))
