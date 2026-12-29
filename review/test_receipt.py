"""Disposable signature rehearsal. No path is signed persistently or trusted for release."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bundle import verify
from build import ROOT
sys.path.insert(0,str(ROOT))
from tools.verify_release import verify as authenticate

def test(inputs,path):
    _,digest=verify(inputs,path)
    key=Ed25519PrivateKey.generate()
    public=key.public_key().public_bytes_raw().hex()
    wrong=Ed25519PrivateKey.generate().public_key().public_bytes_raw().hex()
    signature=key.sign(b'guardian-release-v1\0'+bytes.fromhex(digest)).hex()
    receipt=dict(schema=1,algorithm='Ed25519-SHA256-v1',public_key=public,
                 signature=signature,sha256=digest)
    with TemporaryDirectory() as tmp:
        m=Path(tmp)/'ephemeral.json'
        m.write_text(json.dumps(receipt))
        if authenticate(path,m,public)!=digest:
            raise ValueError('wrong receipt')
        for trust,change in ((wrong,{}),(public,{'signature':'00'*64}),(public,{'sha256':'00'*32})):
            m.write_text(json.dumps(receipt|change))
            try:
                authenticate(path,m,trust)
            except (ValueError,InvalidSignature):
                continue
            raise ValueError('invalid control accepted')
        altered=Path(tmp)/'changed.zip'
        altered.write_bytes(path.read_bytes()+b'changed')
        m.write_text(json.dumps(receipt))
        try:
            authenticate(altered,m,public)
        except ValueError:
            print('PASS disposable receipt, wrong trust, signature, digest and changed bytes')
        else:
            raise RuntimeError('tamper accepted')

if __name__=='__main__':
    test(Path(sys.argv[1]),Path(sys.argv[2]))
