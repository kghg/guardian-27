"""Explicit enrollment of a locally installed extension ID into private server config."""
import argparse,json,os,re,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from guardian import load_config

def enroll(path,extension_id):
    if not re.fullmatch(r"[a-p]{32}",extension_id):raise ValueError("invalid Chrome extension ID")
    p=Path(path)
    if not p.is_file() or p.is_symlink():raise ValueError("existing private config required")
    cfg=load_config(p);cfg['allowed_origins']=['chrome-extension://'+extension_id]
    fd,tmp=tempfile.mkstemp(prefix='.guardian-',dir=p.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(cfg,f,indent=2,ensure_ascii=False);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('config');p.add_argument('extension_id');a=p.parse_args();enroll(a.config,a.extension_id);print('Origin enrolled; restart server. No token printed.')
