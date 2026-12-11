"""Prepare exact reviewed NudeNet weight from a verified local wheel (no network).
Does not install or execute the wheel, does not sign or activate the result.
"""
import argparse, hashlib, json, shutil, tempfile, zipfile, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def prepare(wheel,output,metadata=None):
    meta=metadata or json.loads((ROOT/'manifests/nudenet-wheel.json').read_text())
    wheel=Path(wheel);out=Path(output).resolve();manifest=out.with_suffix('.manifest.json')
    if wheel.name!=meta['wheel']:raise ValueError('wheel filename')
    with wheel.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=meta['sha256']:raise ValueError('wheel digest')
    if out.exists() or manifest.exists():raise FileExistsError('choose a new directory')
    out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(wheel) as z, tempfile.TemporaryDirectory(dir=out.parent) as d:
        entries=[i for i in z.infolist() if i.filename=='nudenet/320n.onnx']
        if len(entries)!=1 or not 0<entries[0].file_size<=64*1024*1024:raise ValueError('weight missing or size')
        stage=Path(d)/'visual';stage.mkdir();target=stage/'320n.onnx'
        with z.open(entries[0]) as src,target.open('xb') as dst:shutil.copyfileobj(src,dst)
        with target.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
        payload=dict(name='NudeNet-320n',version=meta['version'],source=meta['source'],license=meta['license'],files={'320n.onnx':h},wheel_sha256=meta['sha256'])
        os.replace(stage,out)
        with manifest.open('x',encoding='utf-8') as f:json.dump(payload,f,indent=2)
    return out,manifest
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('wheel');p.add_argument('output');p.add_argument('--reviewed-license',action='store_true',required=True);a=p.parse_args()
    print('Prepared, NOT activated:',*prepare(a.wheel,a.output))
