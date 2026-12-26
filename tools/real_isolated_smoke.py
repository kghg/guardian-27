"""Real isolated-server inference on synthetic neutral image/GIF/video. No live browsing."""
import base64,http.client,io,json,os,socket,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.setup_hybrid import configure
from PIL import Image
from secure_ipc import Channel

def main(visual_mode="320n"):
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);path=configure(p/'config.json',p/'trust',silent_video=True,visual_mode=visual_mode);cfg=json.loads(path.read_text());s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close();cfg['port']=port;path.write_text(json.dumps(cfg))
  os.environ["ORT_DISABLE_TELEMETRY"] = "1"
  channel=Channel(cfg['token']);proc=subprocess.Popen([sys.executable,'-u',str(ROOT/'server.py'),str(path)],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  def req(route,body=None):
   c=http.client.HTTPConnection('127.0.0.1',port,timeout=35)
   try:
    c.request('GET','/health');hello=c.getresponse();client=Channel(cfg['token'],json.loads(hello.read())['ipc_session']);wire=client.pack(route,body or b'');c.request('POST','/ipc/v2',wire,{'Content-Type':'application/octet-stream'});r=c.getresponse();assert r.status==200,r.status;return json.loads(client.open(wire[:12],r.read()))
   finally:c.close()
  try:
   for i in range(100):
    if proc.poll() is not None:raise RuntimeError('isolated server exited')
    try:h=req('/health');break
    except OSError:time.sleep(.1)
   else:raise RuntimeError('startup timeout')
   assert h['detector'], 'actual detector unavailable'
   a=Image.new('RGB',(64,64),'blue');b=io.BytesIO();a.save(b,format='PNG');cases=[('image','/check/image',b.getvalue())]
   b=io.BytesIO();a.save(b,format='GIF',save_all=True,append_images=[Image.new('RGB',(64,64),'green')],duration=100,loop=0);cases.append(('gif','/check/image',b.getvalue()))
   v=p/'neutral.mp4';subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=64x64:r=5:d=0.6','-c:v','libx264','-threads','1',str(v)],check=True,timeout=10);cases.append(('video','/check/video',v.read_bytes()))
   result={}
   for name,route,data in cases:
    start=time.monotonic();r=req(route,data);result[name]={'decision':r.get('decision'),'ms':round((time.monotonic()-start)*1000,2),'render_present':bool(r.get('render_data'))};assert r.get('decision')=='allow',str({k:v for k,v in r.items() if k!='render_data'})
   print(json.dumps({'status':'PASS','visual_mode':visual_mode,'actual_model':True,'kernel_filter':True,'synthetic_neutral_only':True,'results':result},indent=2))
  finally:
   proc.terminate();out,err=proc.communicate(timeout=10)
   if err:print('Runtime stderr present (not dumped; review locally if needed).')
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--visual-mode',choices=['320n','320n-s2','dual','cascade'],default='320n');main(p.parse_args().visual_mode)
