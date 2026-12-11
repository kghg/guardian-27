# Run from Guardian root with verified dependencies: python -c "$(cat reports/REV_F/smoke_av.py)"
import io,json,tempfile,time,subprocess,wave
from pathlib import Path
from tools.setup_hybrid import configure
from guardian import Guardian
with tempfile.TemporaryDirectory() as d:
 p=Path(d);cfg=json.loads(configure(p/"config.json",p/"trust",silent_video=True).read_text())
 cfg["media_process_enabled"]=True
 engine=Guardian(cfg)
 v=p/"neutral.mp4";subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=blue:s=64x64:r=5:d=0.6","-c:v","libx264","-threads","1",str(v)],check=True,timeout=10)
 a=io.BytesIO()
 with wave.open(a,"wb") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(bytes(3200))
 for name,method,data in (("video",engine.check_browser_video,v.read_bytes()),("audio",engine.check_browser_audio,a.getvalue())):
    start=time.monotonic();r=method(data)
    print(json.dumps({"kind":name,"decision":r.get("decision"),"reasons":r.get("reasons"),"canonical":bool(r.get("render_data")),"ms":round((time.monotonic()-start)*1000,2)}),flush=True)
    assert r.get("decision")=="allow" and r.get("render_data")
