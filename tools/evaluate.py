"""Evaluate independently labeled, locally authorized data; outputs aggregate metrics only.
Input JSONL: {kind: text|image|video|audio, label: safe|explicit, language: en|ar|he|other, text: ... OR path: ...}.
Media path must be under --data-root. No data collection, no remote URLs.
Unknown/review are counted as unresolved, not automatically correct classification.
"""
import argparse,collections,json,math,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from guardian import Guardian,load_config

def pct(xs,p):return sorted(xs)[max(0,math.ceil(p*len(xs))-1)] if xs else None
def ratio(a,b):return a/b if b else None
def wilson(a,n):
    if not n:return None
    z=1.96;p=a/n;d=1+z*z/n;m=(p+z*z/(2*n))/d;w=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return [max(0,m-w),min(1,m+w)]

def summarize(c,t):
    tp,tn,fp,fn=(c[k] for k in ('TP','TN','FP','FN'));u=c['unknown_safe']+c['unknown_explicit'];n=sum(c[k] for k in ('TP','TN','FP','FN','unknown_safe','unknown_explicit'))
    precision=ratio(tp,tp+fp);recall=ratio(tp,tp+fn+c['unknown_explicit']);fpr=ratio(fp,fp+tn+c['unknown_safe'])
    return {'n':n,'counts':dict(c),'precision_decided':precision,'recall_all_positives':recall,'recall_95ci':wilson(tp,tp+fn+c['unknown_explicit']),'fpr_confirmed':fpr,'false_or_unresolved_safe':ratio(fp+c['unknown_safe'],fp+tn+c['unknown_safe']),'safe_availability':ratio(tn,fp+tn+c['unknown_safe']),'coverage':ratio(n-u,n),'latency_ms':{f'p{int(p*100)}':pct(t,p) for p in (.5,.95,.99)},'accuracy_all':ratio(tp+tn,n)}

def evaluate(g,rows,root):
    counts=collections.defaultdict(collections.Counter);times=collections.defaultdict(list)
    for i,r in enumerate(rows):
        if i>=100000:raise ValueError('dataset row budget')
        k=r['kind'];label=r['label'];lang=r.get('language','other')
        if k not in ('text','image','video','audio') or label not in ('safe','explicit') or lang not in ('en','ar','he','other'):raise ValueError('dataset schema')
        start=time.monotonic()
        if k=='text':result=g.check_text(r['text'],'post')
        else:
            p=(root/r['path']).resolve(strict=True)
            if root not in p.parents or not p.is_file() or p.stat().st_size>4*1024*1024:raise ValueError('path or size')
            result={'image':g.check_image_bytes,'video':g.check_browser_video,'audio':g.check_browser_audio}[k](p.read_bytes())
        d=result.get('decision','unknown');stat=('TP' if label=='explicit' else 'FP') if d=='block' else ('FN' if label=='explicit' else 'TN') if d=='allow' else 'unknown_'+label
        for group in ('all',k,k+':'+lang):counts[group][stat]+=1;times[group].append((time.monotonic()-start)*1000)
    return {k:summarize(c,times[k]) for k,c in counts.items()}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--data-root',required=True);p.add_argument('--dataset',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    root=Path(a.data_root).resolve();g=Guardian(load_config(a.config))
    with open(a.dataset,encoding='utf-8') as f:r=evaluate(g,(json.loads(l) for l in f if l.strip()),root)
    with open(a.output,'x',encoding='utf-8') as f:json.dump({'policy_id':g.policy_id,'detector':g.has_detector,'semantic':g.semantic is not None,'speech':g.speech is not None,'acoustic':g.acoustic is not None,'results':r},f,indent=2)
