"""Explicit silent local-video export. No URLs, no upload, no automatic playback."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from guardian import Guardian,load_config
from segmented_video import export
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',type=Path,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--accept-silent-export',action='store_true',required=True);a=p.parse_args()
 if not a.config.is_file():p.error('Existing hybrid config required')
 cfg=load_config(a.config)
 if cfg.get("require_native_isolation",True):
  from native_egress import install;install()
 g=Guardian(cfg);
 if not g.has_detector:p.error('Trusted local NudeNet unavailable')
 r=export(a.input,a.output,g.media);print(json.dumps(r,indent=2));sys.exit(0 if r['status']=='complete' else 2)
