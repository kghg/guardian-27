"""Explicit local setup. No downloads, no overwrite of existing configuration or trust keys."""
import argparse, hashlib, json, os, secrets, shutil, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from guardian import DEFAULT_CONFIG
from local_models import verify_model
from signed_updates import canon
from model_trust import verify_signature

def configure(out, trust, *, silent_video=False, visual_mode="320n"):
    out,trust=Path(out).resolve(),Path(trust).resolve()
    if out.exists() or trust.exists():raise FileExistsError('Use new config and private trust directory; existing files not overwritten.')
    if not out.parent.is_dir():raise ValueError('config parent must exist')
    if visual_mode not in ('320n','320n-s2','dual','cascade'):
        raise ValueError('visual mode')
    stem = {'320n': 'visual', '320n-s2': 'visual-s2'}.get(visual_mode, 'visual-dual')
    manifest=ROOT/'models'/f'{stem}.manifest.json';model=ROOT/'models'/stem
    wheel=ROOT/'wheelhouse/nudenet-3.4.2-py3-none-any.whl'
    meta=json.loads((ROOT/'manifests/nudenet-wheel.json').read_text())
    with wheel.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=meta['sha256']:raise ValueError('bundled wheel digest')
    verify_model(model,manifest)
    # Bind the extracted model to the actual official wheel rather than trusting a mutable inventory alone.
    import zipfile
    with zipfile.ZipFile(wheel) as z, z.open('nudenet/320n.onnx') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    with (model/'320n.onnx').open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError('weight mismatch')
    if visual_mode == '320n-s2':
        from visual_stage2 import load_stage2
        load_stage2(model/'nano-s2.onnx')
    elif visual_mode != '320n':
        from visual_cascade import verify_weight
        verify_weight(model/'640m.onnx', 640)
    trust.mkdir(mode=0o700,parents=False)
    public=trust/'public.key';sig=trust/'visual.signature.json'
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization
        key=Ed25519PrivateKey.generate()
        public.write_bytes(key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw))
        payload={'schema':1,'role':'visual','sequence':1,'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest()}
        sig.write_text(json.dumps({'payload':payload,'signature':key.sign(canon(payload)).hex()}))
        del key
        verify_signature(manifest,sig,public,'visual')
        cfg=dict(DEFAULT_CONFIG,protection_profile='local-ai',semantic_required=False, trusted_local_model=False,
            visual_mode=visual_mode, visual_model_dir=str(model),visual_manifest=str(manifest),visual_signature=str(sig),
            model_manifest_public_key=str(public),model_state_dir=str(trust/'state'),require_signed_models=True,
            silent_video=bool(silent_video),token=secrets.token_urlsafe(24))
        for name in ('blocklist','blocklist_extra','allowlist','domains','domains_seed'):
            p=ROOT/cfg[name]
            if name=='blocklist' and not p.exists():p=ROOT/'blocklist.example.txt'
            cfg[name]=str(p)
        fd=os.open(out,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(cfg,f,ensure_ascii=False,indent=2)
    except Exception:
        # Leave administrator-owned keys untouched, even on partial failure.
        raise
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--trust-dir',required=True);p.add_argument('--reviewed-license',action='store_true',required=True);p.add_argument('--silent-video',action='store_true',help='Only display independently verified video with all audio removed.');p.add_argument('--visual-mode',choices=['320n','320n-s2','dual','cascade'],default='320n-s2',help='320n-s2 (Rev O default): 320n + small stage-2 classifier on ambiguous images. dual/cascade: uncalibrated larger 640m model; dual is more conservative than cascade.');a=p.parse_args()
    print('Created configuration:',configure(a.config,a.trust_dir,silent_video=a.silent_video,visual_mode=a.visual_mode));print('No private signing key persisted. Provision a separate offline trust root for future model updates. Keep the config private. Run tools/check_hybrid.py before use.')
