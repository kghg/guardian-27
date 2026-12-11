"""Create a local-only config without silently changing an existing installation."""
import argparse,json,os,secrets,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from guardian import DEFAULT_CONFIG
from profiles import MODES

def create(path,profile):
    if profile not in MODES:raise ValueError('profile')
    cfg=dict(DEFAULT_CONFIG,protection_profile=profile,token=secrets.token_urlsafe(32))
    for name in ('blocklist','domains','domains_seed','blocklist_extra','allowlist','model'):
        if cfg[name]:cfg[name]=str(ROOT/cfg[name])
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(cfg,f,indent=2,ensure_ascii=False)
    return Path(path)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--profile',choices=MODES,default="rules-only");p.add_argument('--output',default='guardian_config.json');a=p.parse_args();print('Created',create(a.output,a.profile),'— token stored locally; no model activated')
