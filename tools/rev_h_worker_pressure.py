
import io,json,tempfile,time,statistics,threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from tools.setup_hybrid import configure
from warm_media import WarmMediaProcess,MAX_REQUESTS
def rss(pid):
 for l in Path(f"/proc/{pid}/status").read_text().splitlines():
  if l.startswith("VmRSS:"):return int(l.split()[1])
def main():
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);cfg=json.loads(configure(p/"config.json",p/"trust",silent_video=True).read_text())
  buf=io.BytesIO();Image.new("RGB",(64,64),"blue").save(buf,format="PNG");data=buf.getvalue()
  w=WarmMediaProcess(cfg)
  try:
   rows=[]
   for i in range(MAX_REQUESTS+1):
    start=time.monotonic();r=w.run("image",data);ms=(time.monotonic()-start)*1000
    assert r["decision"]=="allow",r.get("reasons")
    rows.append((w.proc.pid,ms,rss(w.proc.pid)))
   assert len({r[0] for r in rows[:-1]})==1 and rows[-1][0]!=rows[0][0]
   barrier=threading.Barrier(8)
   def call(i):
    barrier.wait(5)
    r=w.run("image",data)
    return (r["decision"],r.get("reasons",[]))
   with ThreadPoolExecutor(max_workers=8) as ex: decisions=list(ex.map(call,range(8)))
   assert any(x[0]=="allow" for x in decisions)
   assert all(x[0]=="allow" or x[1]==["warm-media-busy"] for x in decisions)
   print(json.dumps({"generation_requests":MAX_REQUESTS,"recycle_pass":True,"max_sampled_rss_kib":max(r[2] for r in rows),"warm_median_ms":statistics.median(r[1] for r in rows[1:-1]),"warm_max_ms":max(r[1] for r in rows[1:-1]),"parallel_allow":sum(x[0]=="allow" for x in decisions),"parallel_busy":sum(x[1]==["warm-media-busy"] for x in decisions),"scope":"synthetic neutral image; real model; RSS sampled after requests, not peak"}))
  finally:w.close()
if __name__=="__main__":main()
