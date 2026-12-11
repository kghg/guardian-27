# Run from Guardian root with verified dependencies: python -c "$(cat reports/REV_F/smoke_image.py)"
import io,json,tempfile,time
from pathlib import Path
from PIL import Image
from tools.setup_hybrid import configure
from media_process import MediaProcess
from guardian import Guardian
with tempfile.TemporaryDirectory() as d:
 p=Path(d);cfg=json.loads(configure(p/"config.json",p/"trust",silent_video=True).read_text())
 cfg["media_process_enabled"]=True
 engine=Guardian(cfg)
 a=io.BytesIO();Image.new("RGB",(64,64),"blue").save(a,format="PNG")
 start=time.monotonic();result=engine.check_image_bytes(a.getvalue())
 print(json.dumps({"decision":result.get("decision"),"reasons":result.get("reasons"),"canonical":bool(result.get("render_data")),"ms":round((time.monotonic()-start)*1000,2)}))
 assert result.get("decision")=="allow" and result.get("render_data","").startswith("data:image/png;base64,")
 assert engine.check_image_bytes(b"bad image")["decision"]=="unknown"
