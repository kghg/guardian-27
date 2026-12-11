"""Offline signed rules activation, atomic pointer, pinned Ed25519 trust root."""
import argparse,hashlib,json,os,tempfile,re,stat
from pathlib import Path
from process_lock import exclusive_lock
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives import serialization
NAMES={'blocklist.txt':'blocklist','blocklist_extra.txt':'blocklist_extra','allowlist.txt':'allowlist','domains.txt':'domains','domains.seed.txt':'domains_seed'}
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
from bounded_file import read

def keygen(private,public):
    k=Ed25519PrivateKey.generate()
    for p,b,mode in [(private,k.private_bytes(serialization.Encoding.Raw,serialization.PrivateFormat.Raw,serialization.NoEncryption()),0o600),(public,k.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw),0o644)]:
        fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,mode)
        with os.fdopen(fd,'wb') as f:f.write(b)
def sign(d,seq,private):
    d=Path(d)
    if type(seq)!=int or not 1<=seq<=2**63-1:raise ValueError('sequence')
    raw=canon({'schema':1,'sequence':seq,'files':{n:sha(read(d/n)) for n in NAMES}})
    (d/'manifest.json').write_bytes(raw);(d/'manifest.sig').write_bytes(Ed25519PrivateKey.from_private_bytes(read(private,32)).sign(raw))
def verify(d,public):
    d=Path(d)
    if d.is_symlink() or set(p.name for p in d.iterdir())!=set(NAMES)|{'manifest.json','manifest.sig'}:raise ValueError('file set')
    raw=read(d/'manifest.json',8192);Ed25519PublicKey.from_public_bytes(read(public,32)).verify(read(d/'manifest.sig',64),raw);m=json.loads(raw)
    if canon(m)!=raw or set(m)!={'schema','sequence','files'} or m['schema']!=1 or type(m['sequence'])!=int or not 1<=m['sequence']<=2**63-1 or set(m['files'])!=set(NAMES):raise ValueError('schema')
    for n,h in m['files'].items():
        b=read(d/n);t=b.decode('utf-8')
        if sha(b)!=h or '\x00' in t or any(len(x)>2048 for x in t.splitlines()):raise ValueError('rule data')
    return m,sha(raw)
def active(root,public):
    root=Path(root);s=json.loads(read(root/'active.json',4096))
    if set(s)!={'sequence','digest'} or type(s['sequence'])!=int or not re.fullmatch('[0-9a-f]{64}',s['digest']):raise ValueError('state')
    d=root/f"release-{s['sequence']}-{s['digest']}";m,h=verify(d,public)
    if s!={'sequence':m['sequence'],'digest':h}:raise ValueError('state mismatch')
    return {k:str((d/n).resolve()) for n,k in NAMES.items()}
def activate(source,root,public):
    source,root=Path(source),Path(root);root.mkdir(mode=0o700,parents=True,exist_ok=True);lock=root/'activation.lock'
    with exclusive_lock(lock):
        m,h=verify(source,public)
        if (root/'active.json').exists():
            active(root,public)
            if m['sequence']<=json.loads(read(root/'active.json',4096))['sequence']:raise ValueError('rollback/replay')
        elif any(root.glob('release-*')):raise ValueError('state missing')
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            t=Path(tmp);stage=t/'stage';stage.mkdir()
            for n in set(NAMES)|{'manifest.json','manifest.sig'}:(stage/n).write_bytes(read(source/n))
            if verify(stage,public)!=(m,h):raise ValueError('source changed')
            target=root/f"release-{m['sequence']}-{h}"
            if target.exists():raise ValueError('existing release')
            os.replace(stage,target);ptr=t/'pointer'
            with ptr.open('wb') as f:f.write(canon({'sequence':m['sequence'],'digest':h}));f.flush();os.fsync(f.fileno())
            os.replace(ptr,root/'active.json')
        return m['sequence']
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='cmd',required=True)
    k=s.add_parser('keygen');k.add_argument('private');k.add_argument('public')
    k=s.add_parser('sign');k.add_argument('directory');k.add_argument('sequence',type=int);k.add_argument('private')
    k=s.add_parser('activate');k.add_argument('directory');k.add_argument('root');k.add_argument('public')
    k=s.add_parser('verify');k.add_argument('directory');k.add_argument('public')
    a=p.parse_args()
    if a.cmd=='keygen':keygen(a.private,a.public)
    elif a.cmd=='sign':sign(a.directory,a.sequence,a.private)
    elif a.cmd=='activate':print(activate(a.directory,a.root,a.public))
    else:print(verify(a.directory,a.public)[0]['sequence'])
if __name__=='__main__':main()
