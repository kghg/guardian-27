"""Verify exact archive against an independently trusted raw Ed25519 public key."""
import argparse,hashlib,json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def verify(archive,receipt,expected_public_key):
    m=json.loads(Path(receipt).read_text(encoding='utf-8'))
    if m['schema']!=1 or m['algorithm']!='Ed25519-SHA256-v1' or m['public_key']!=expected_public_key:raise ValueError('release trust mismatch')
    with Path(archive).open('rb') as f:d=hashlib.file_digest(f,'sha256').digest()
    if d.hex()!=m['sha256']:raise ValueError('release digest mismatch')
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(expected_public_key)).verify(bytes.fromhex(m['signature']),b'guardian-release-v1\0'+d)
    return d.hex()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive');p.add_argument('receipt');p.add_argument('--trusted-public-key',required=True,help='Obtain separately from trusted release owner, not from archive');a=p.parse_args();print('PASS archive signature:',verify(a.archive,a.receipt,a.trusted_public_key))
