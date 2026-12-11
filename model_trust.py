"""Ed25519 signatures for reviewed model inventories, with per-role monotonic activation.
The private signing key is never part of the runtime. Local administrator owns state.
"""
import hashlib,json,os,tempfile,re
from pathlib import Path
from process_lock import exclusive_lock
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from signed_updates import canon,read

def sign_manifest(manifest, sequence, role, private, output):
    if type(sequence)!=int or sequence<1 or role not in ('semantic','speech','acoustic','visual'):raise ValueError('role/sequence')
    raw=canon({'schema':1,'role':role,'sequence':sequence,'manifest_sha256':hashlib.sha256(read(manifest)).hexdigest()})
    sig=Ed25519PrivateKey.from_private_bytes(read(private,32)).sign(raw).hex()
    with Path(output).open('x',encoding='utf-8') as f:json.dump({'payload':json.loads(raw),'signature':sig},f)

def verify_signature(manifest,signature,public,role):
    envelope=json.loads(read(signature,16384));m=envelope['payload']
    if set(envelope)!={'payload','signature'} or set(m)!={'schema','role','sequence','manifest_sha256'} or m['schema']!=1 or m['role']!=role or type(m['sequence'])!=int or not 1<=m['sequence']<=2**63-1:raise ValueError('signature schema')
    Ed25519PublicKey.from_public_bytes(read(public,32)).verify(bytes.fromhex(envelope['signature']),canon(m))
    if hashlib.sha256(read(manifest)).hexdigest()!=m['manifest_sha256']:raise ValueError('manifest digest')
    return m

def authorize(manifest,signature,public,role,state_dir):
    m=verify_signature(manifest,signature,public,role)
    root=Path(state_dir);root.mkdir(mode=0o700,parents=True,exist_ok=True)
    path=root/(role+'.json');lock=root/(role+'.lock')
    with exclusive_lock(lock):
        if path.exists():
            old=json.loads(read(path,4096));seq=old['sequence']
            if m['sequence']<seq or (m['sequence']==seq and m!=old):raise ValueError('model rollback/equivocation')
        with tempfile.NamedTemporaryFile(mode='wb',dir=root,delete=False) as f:
            tmp=f.name;f.write(canon(m));f.flush();os.fsync(f.fileno())
        try:os.replace(tmp,path)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        return m

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('role',choices=['semantic','speech','acoustic','visual']);p.add_argument('manifest');p.add_argument('sequence',type=int);p.add_argument('private');p.add_argument('output');a=p.parse_args();sign_manifest(a.manifest,a.sequence,a.role,a.private,a.output)
