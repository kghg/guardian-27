"""Real local inference on neutral synthetic data; smoke test, never accuracy proof."""
import argparse,json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from guardian import Guardian,load_config

def run(g):
    import numpy as np
    checks=[]
    cases=[('visual',g.media.detector if g.has_detector else None,lambda m:m.score_array(np.zeros((320,320,3),dtype=np.uint8))),('semantic',g.semantic,lambda m:m.classify('The weather forecast is sunny.')),('speech',g.speech,lambda m:m.transcribe(b'\0'*32000)),('acoustic',g.acoustic,lambda m:m.classify(b'\0'*64000))]
    for name,model,fn in cases:
        start=time.monotonic()
        if model is None:checks.append(dict(role=name,status='NOT RUN',reason='model not configured or loading failed'));continue
        try:
            fn(model);checks.append(dict(role=name,status='PASS',milliseconds=round((time.monotonic()-start)*1000,3)))
        except Exception as exc:checks.append(dict(role=name,status='FAIL',reason=type(exc).__name__))
    return checks
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    if not Path(a.config).is_file():raise SystemExit('Existing configuration required; no automatic activation.')
    g=Guardian(load_config(a.config));rows=run(g)
    with Path(a.output).open('x',encoding='utf-8') as f:json.dump({'checks':rows,'accuracy':'NOT RUN'},f,indent=2)
    print([(r['role'],r['status']) for r in rows]);raise SystemExit(1 if any(r['status']=='FAIL' for r in rows) else 2 if any(r['status']!='PASS' for r in rows) else 0)
