"""Explicit network setup only. Download pinned candidate snapshots without remote code.
The output inventory is a local digest, NOT independent authenticity or calibration.
Review sources, license, model files and validation, then sign with your own key.
"""
import argparse,hashlib,json,shutil,tempfile,os
from pathlib import Path
CANDIDATES={
 'semantic':('MoritzLaurer/mDeBERTa-v3-base-mnli-xnli','704310ca0bb8eb15bca150fc1e11083cd423dd02','mit',('README.md','config.json','model.safetensors','added_tokens.json','special_tokens_map.json','spm.model','tokenizer.json','tokenizer_config.json')),
 'speech':('Systran/faster-whisper-tiny','518d6e0b5a068b278f66842b17377f9523de5cd1','mit',('README.md','config.json','model.bin','tokenizer.json','vocabulary.txt')),
}
def prepare(role,output):
    from huggingface_hub import hf_hub_download
    repo,revision,license,names=CANDIDATES[role];out=Path(output).resolve();manifest=out.with_suffix('.manifest.json')
    if out.exists() or manifest.exists():raise FileExistsError('choose new directory')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        stage=Path(d)/'model';stage.mkdir();files={};size=0
        for name in names:
            source=Path(hf_hub_download(repo_id=repo,filename=name,revision=revision,token=False,endpoint='https://huggingface.co'))
            size+=source.stat().st_size
            if size>1024**3:raise ValueError('download budget')
            dest=stage/name;shutil.copyfile(source,dest)
            with dest.open('rb') as f:files[name]=hashlib.file_digest(f,'sha256').hexdigest()
        os.replace(stage,out)
        with manifest.open('x',encoding='utf-8') as f:json.dump(dict(name=repo,version=revision,source=f'https://huggingface.co/{repo}/tree/{revision}',license=license,files=files),f,indent=2)
    print('Prepared, NOT activated:',out,manifest)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('role',choices=CANDIDATES);p.add_argument('output');p.add_argument('--allow-network',action='store_true',required=True);p.add_argument('--reviewed-license',action='store_true',required=True);a=p.parse_args();prepare(a.role,a.output)
