# Run from Guardian root with verified dependencies: python -c "$(cat reports/REV_F/smoke_pair.py)"
import json,tempfile,time
from pathlib import Path
from fractions import Fraction
from tools.setup_hybrid import configure
from guardian import Guardian
from stream_guard import AVWindowGate
with tempfile.TemporaryDirectory() as d:
 p=Path(d);cfg=json.loads(configure(p/"config.json",p/"trust",silent_video=True).read_text())
 engine=Guardian(cfg)
 gate=AVWindowGate(engine.media,"fixture",engine.check_text)
 frame=bytes([255,0,0])*(64*64)
 start=time.monotonic()
 approved=gate.submit(0,"fixture",64,64,Fraction(5),[frame,frame],bytes(12800))
 assert approved and approved.video.frames==2 and approved.audio.samples==6400
 print(json.dumps({"paired":True,"frames":approved.video.frames,"samples":approved.audio.samples,"ms":round((time.monotonic()-start)*1000,2)}))
