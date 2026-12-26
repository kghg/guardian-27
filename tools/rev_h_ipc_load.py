
import concurrent.futures,http.client,json,os,socket,subprocess,sys,tempfile,threading,time,statistics
from pathlib import Path
from guardian import load_config
from secure_ipc import Channel
def run():
 with tempfile.TemporaryDirectory() as d:
  cfgpath=Path(d)/"config.json";cfg=load_config(cfgpath)
  with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
  cfg.update(port=port,protection_profile="rules-only")
  cfgpath.write_text(json.dumps(cfg));cfgpath.chmod(0o600)
  os.environ["ORT_DISABLE_TELEMETRY"] = "1"
  proc=subprocess.Popen([sys.executable,"-u","server.py",str(cfgpath)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  def health():
   c=http.client.HTTPConnection("127.0.0.1",port,timeout=3)
   try:c.request("GET","/health");r=c.getresponse();return json.loads(r.read())["ipc_session"]
   finally:c.close()
  try:
   for i in range(100):
    try:session=health();break
    except (OSError,KeyError):time.sleep(.05)
   else:raise RuntimeError("health unavailable")
   barrier=threading.Barrier(32)
   def request(i):
    ch=Channel(cfg["token"],session);barrier.wait(10);started=time.monotonic()
    retries=0
    for attempt in range(5):
     wire=ch.pack("/check/text",json.dumps({"text":"neutral weather fixture "+str(i),"kind":"post"}).encode())
     c=http.client.HTTPConnection("127.0.0.1",port,timeout=5)
     try:
      c.request("POST","/ipc/v2",wire,{"Content-Type":"application/octet-stream"})
      r=c.getresponse();raw=r.read()
      if r.status==503:
       assert r.getheader("Retry-After")=="1"
       if r.getheader("Content-Type")=="application/octet-stream":
        assert json.loads(ch.open(wire[:12],raw))["retryable"] is True
       retries+=1
      else:
       assert r.status==200,(r.status,)
       out=json.loads(ch.open(wire[:12],raw))
       assert out["decision"]=="allow",out.get("decision")
       return (retries,(time.monotonic()-started)*1000)
     finally:c.close()
     time.sleep(1+0.02*i)
    raise RuntimeError("retry exhaustion")
   with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool:results=list(pool.map(request,range(32)))
   assert health()==session
   print(json.dumps({"successful":len(results),"retries":sum(x[0] for x in results),"median_ms":statistics.median(x[1] for x in results),"max_ms":max(x[1] for x in results),"scope":"real loopback encrypted text rules only, 32 clients; fresh nonce on retry"}))
  finally:
   proc.terminate()
   try:proc.wait(5)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
if __name__=="__main__":run()
