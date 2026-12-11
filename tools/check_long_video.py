"""Actual local NudeNet smoke test: neutral video longer than legacy ten seconds."""
import argparse,json,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.setup_hybrid import configure
from guardian import Guardian,load_config
from segmented_video import export

def main():
 p=argparse.ArgumentParser();p.add_argument('--output');a=p.parse_args()
 with tempfile.TemporaryDirectory() as d:
  t=Path(d);cfg=configure(t/'config.json',t/'trust',silent_video=True);g=Guardian(load_config(cfg))
  if not g.has_detector:result={'status':'NOT RUN','reason':'trusted detector unavailable'}
  else:
   video=t/'neutral.mp4';subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=64x64:r=5:d=12','-c:v','libx264','-threads','1',str(video)],check=True,timeout=15)
   begin=time.monotonic();r=export(video,t/'checked',g.media);m=json.loads((t/'checked/manifest.json').read_text());elapsed=time.monotonic()-begin
   result=dict(status='PASS' if r['status']=='complete' and sum(c['frames'] for c in m['clips'])==60 else 'FAIL',source_seconds=12,decoded_frames=sum(c['frames'] for c in m['clips']),segments=r['segments'],elapsed_seconds=round(elapsed,3),audio=m['audio'],accuracy='NOT RUN',fixture='neutral static synthetic, exact duplicates',detector='actual NudeNet 3.4.2 / 320n')
 print(json.dumps(result,indent=2));
 if a.output:Path(a.output).write_text(json.dumps(result,indent=2)+'\n')
 return 0 if result['status']=='PASS' else 2
if __name__=='__main__':raise SystemExit(main())
