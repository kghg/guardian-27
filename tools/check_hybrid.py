"""Actual inference readiness: never substitutes mocks. Run on the installed desktop."""
import argparse,sys,time,json,shutil,io,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from guardian import Guardian,load_config

def run(config):
    checks={};g=Guardian(load_config(config));checks['profile']=g.cfg['protection_profile'];checks['detector_loaded']=g.has_detector
    if not g.has_detector:return dict(checks, status='NOT RUN',reason='actual visual runtime unavailable')
    import numpy as np
    from PIL import Image
    start=time.monotonic();score=g.media.detector.score_array(np.zeros((320,320,3),np.uint8));checks['real_inference_ms']=round((time.monotonic()-start)*1000,2);checks['neutral_score']=score
    def image(animated=False):
        b=io.BytesIO();a=Image.new('RGB',(64,64),'blue')
        if animated:a.save(b,format='GIF',save_all=True,append_images=[Image.new('RGB',(64,64),'green')],duration=100,loop=0)
        else:a.save(b,format='PNG')
        r=g.check_image_bytes(b.getvalue());return {k:v for k,v in r.items() if k!='render_data'}
    checks['image']=image();checks['gif']=image(True)
    if shutil.which('ffmpeg') and shutil.which('ffprobe'):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sample.mp4';subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=64x64:r=5:d=0.6','-c:v','libx264','-threads','1',str(p)],check=True,timeout=10)
            r=g.check_browser_video(p.read_bytes());checks['video']={k:v for k,v in r.items() if k!='render_data'}
    else:checks['video']={'decision':'unknown','reasons':['ffmpeg-unavailable']}
    checks['status']='PASS' if all(checks[k].get('decision')=='allow' for k in ('image','gif','video')) else 'PARTIAL';checks['accuracy']='NOT RUN';return checks
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--output');a=p.parse_args();assert Path(a.config).is_file(),'existing config required';r=run(a.config);s=json.dumps(r,indent=2);print(s)
    if a.output:
        with open(a.output,'x') as f:f.write(s+'\n')
    raise SystemExit(0 if r['status']=='PASS' else 2)
