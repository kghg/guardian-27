"""Inspect a local approved test file, without printing raw bytes or transcripts."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from guardian import Guardian,load_config
p=argparse.ArgumentParser();p.add_argument('file');p.add_argument('--config',default='guardian_config.json');a=p.parse_args();cfg=load_config(a.config)
if cfg.get("require_native_isolation",True):
 from native_egress import install;install()
g=Guardian(cfg);f=Path(a.file)
if f.suffix.lower() in ('.png','.gif','.webp','.jpg','.jpeg','.bmp','.apng'):
    if f.stat().st_size>12*1024*1024:raise SystemExit('input too large')
    r=g.check_image_bytes(f.read_bytes())
else:r=g.check_media_path(str(f))
print(json.dumps({k:v for k,v in r.items() if k not in ('render_data','file','ocr_hits')},ensure_ascii=False))
