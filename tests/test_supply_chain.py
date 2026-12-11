import sys,tempfile,unittest,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.wheel_lock import candidate,checked_lock,inventory
from tools.verify_release import verify
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
class SupplyChain(unittest.TestCase):
 def test_wheel_lock(self):
  wheels = {item['name']: item for item in inventory(ROOT/'wheelhouse')}
  # Rev N: complete runtime closure (16 wheels), PyPI-verified except the documented local Pillow build.
  self.assertEqual(set(wheels), {'cffi', 'coloredlogs', 'cryptography', 'flatbuffers', 'humanfriendly', 'mpmath', 'nudenet', 'numpy', 'onnxruntime', 'opencv-python-headless', 'packaging', 'pillow', 'protobuf', 'pycparser', 'pytesseract', 'sympy'})
  self.assertEqual(wheels['cryptography']['version'], '51.0.1')
  self.assertEqual(wheels['cryptography']['sha256'], 'da039a0be9bf0d9f45d9993dc73335791f254049fb0acedf83b8af86d6dd99d4')
  self.assertEqual(wheels['pillow']['version'], '13.0.0')
  local = json.loads((ROOT/'manifests/pillow-local-build.json').read_text())
  self.assertEqual(wheels['pillow']['sha256'], local['sha256'])
  self.assertNotEqual(wheels['pillow']['sha256'], '5f56499c1a74d2b862beb0c33b8016f99d095858455df9d21583bbbc1c15b582', 'quarantined Brotli 1.2.0 wheel must not return')
  downloads = {f['name']: f['sha256'] for f in json.loads((ROOT/'manifests/runtime-downloads.json').read_text())['files']}
  for item in wheels.values():
   if item['name'] != 'pillow': self.assertEqual(downloads.get(item['filename']), item['sha256'], item['filename'])
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'lock';p.write_text(candidate(ROOT/'wheelhouse'));self.assertEqual(checked_lock(p),p.read_text());p.write_text('--index-url https://example.invalid\n');self.assertRaises(ValueError,checked_lock,p);p.write_text('foo @ https://example.invalid/a.whl\n');self.assertRaises(ValueError,checked_lock,p)
 def test_release_signature(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'archive';p.write_bytes(b'neutral artifact');h=hashlib.sha256(p.read_bytes()).digest();k=Ed25519PrivateKey.generate();pub=k.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw).hex();m=Path(d)/'receipt';m.write_text(json.dumps({'schema':1,'algorithm':'Ed25519-SHA256-v1','sha256':h.hex(),'public_key':pub,'signature':k.sign(b'guardian-release-v1\0'+h).hex()}));self.assertEqual(verify(p,m,pub),h.hex());self.assertRaises(ValueError,verify,p,m,'0'*64);p.write_bytes(b'changed');self.assertRaises(ValueError,verify,p,m,pub)
if __name__=='__main__':unittest.main(verbosity=2)
