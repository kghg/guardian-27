import os
os.environ["ORT_DISABLE_TELEMETRY"] = "1"
import sys,time,json,hashlib,resource,platform
from pathlib import Path
import numpy as np, onnxruntime as ort
from nudenet.nudenet import _read_image,_postprocess
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--guardian-root',required=True,type=Path);parser.add_argument('--models',required=True,type=Path);args=parser.parse_args()
sys.path.insert(0,str(args.guardian_root.resolve()))
from native_egress import install
from visual_cascade import verify_weight
root=args.models.resolve()
for n in (320,640):verify_weight(root/('320n.onnx' if n==320 else '640m.onnx'),n)
install();ort.disable_telemetry_events();options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1;options.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
results={}
for n in (320,640):
 p=root/('320n.onnx' if n==320 else '640m.onnx');start=time.perf_counter();session=ort.InferenceSession(str(p),sess_options=options,providers=['CPUExecutionProvider']);load=(time.perf_counter()-start)*1000
 meta=session.get_modelmeta().custom_metadata_map
 cases=[]
 for w,h in [(96,96),(400,100),(100,401)]:
  y,x=np.indices((h,w));im=np.stack([(x*3+y)%256,(y*5+13)%256,(x+y*2)%256],axis=-1).astype(np.uint8)
  blob,xr,yr,xp,yp,ow,oh=_read_image(im,n);raw=session.run(['output0'],{'images':blob});times=[]
  for _ in range(5):
   t=time.perf_counter();raw=session.run(['output0'],{'images':blob});times.append(round((time.perf_counter()-t)*1000,3))
  a=raw[0];assert a.shape==(1,22,2100 if n==320 else 8400) and np.isfinite(a).all() and np.all((a[:,4:,:]>=0)&(a[:,4:,:]<=1))
  cases.append({'dimensions':[w,h],'tensor_shape':list(blob.shape),'output_shape':list(a.shape),'raw_output_sha256':hashlib.sha256(a.tobytes()).hexdigest(),'warm_ms':times,'median_ms':round(float(np.median(times)),3),'detections':_postprocess(raw,xp,yp,xr,yr,ow,oh,n,n)})
 results[str(n)]={'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),'bytes':p.stat().st_size,'load_ms':round(load,3),'metadata':meta,'cases':cases}
 del session
print(json.dumps({'scope':'neutral synthetic; not accuracy or native device benchmark','python':platform.python_version(),'ort':ort.__version__,'provider':'CPUExecutionProvider','intra_threads':2,'native_egress_installed':True,'results':results},indent=2))
