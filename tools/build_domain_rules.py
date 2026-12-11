"""Build Chrome's packaged request gate from existing reviewed seed domains only."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def compile_rules(text):
    domains=set()
    for line in text.splitlines():
        line=line.split('#',1)[0].strip()
        if not line:continue
        parts=line.split()
        if len(parts)>1 and (len(parts)!=2 or parts[0] not in ('0.0.0.0','127.0.0.1','::')):raise ValueError('domain line')
        d=parts[-1].lower().rstrip('.').encode('idna').decode('ascii');labels=d.split('.')
        if len(d)>253 or len(labels)<2 or not re.fullmatch(r'[a-z]{2,63}|xn--[a-z0-9-]{1,59}',labels[-1]) or any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',x) for x in labels):raise ValueError('invalid domain')
        domains.add(d)
        if len(domains)>10000:raise ValueError('domain budget')
    return [{'id':i,'priority':1,'action':{'type':'block'},'condition':{'urlFilter':'||'+d+'^','resourceTypes':['main_frame','sub_frame']}} for i,d in enumerate(sorted(domains),1)]
if __name__=='__main__':
    r=compile_rules((ROOT/'domains.seed.txt').read_text());(ROOT/'extension/domain_rules.json').write_text(json.dumps(r,indent=2)+'\n');print('Generated',len(r),'static navigation rules')
