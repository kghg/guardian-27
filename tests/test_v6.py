"""Local privacy and trust contracts; no real NudeNet weights used in fixture tests."""
import sys,os,unittest,subprocess,tempfile,zipfile,hashlib,json,socket,io
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.chdir(ROOT)
from runtime_privacy import install,loopback
from tools.prepare_visual import prepare
from guardian import Guardian,DEFAULT_CONFIG
class Privacy(unittest.TestCase):
    def test_loopback_validation(self):
        for h in ['127.0.0.1','::1']:self.assertTrue(loopback(h))
        for h in ['example.test','8.8.8.8','0.0.0.0','::','192.168.1.1',None]:self.assertFalse(loopback(h))
    def test_audit_denies_network_before_resolution(self):
        code='''from runtime_privacy import install
import socket,os
install()
for fn in [lambda:socket.getaddrinfo('example.invalid',443),lambda:socket.socket().connect(('192.0.2.1',443)),lambda:socket.socket().bind(('0.0.0.0',0)),lambda:socket.socket(socket.AF_INET,socket.SOCK_DGRAM).sendto(b'neutral',('192.0.2.1',9))]:
 try:fn()
 except PermissionError:pass
 else:raise AssertionError('network not denied')
s=socket.socket();s.bind(('127.0.0.1',0));s.listen();c=socket.create_connection(s.getsockname());a,_=s.accept();c.sendall(b'local');assert a.recv(5)==b'local';a.close();c.close();s.close();assert os.environ['HF_HUB_DISABLE_TELEMETRY']=='1'
'''
        r=subprocess.run([sys.executable,'-c',code],cwd=ROOT,capture_output=True,text=True,timeout=5);self.assertEqual(r.returncode,0,r.stderr)
    def test_visual_missing_is_unknown(self):
        g=Guardian(dict(DEFAULT_CONFIG));self.assertFalse(g.has_detector);self.assertEqual(g.check_image_bytes(b'neutral')['decision'],'unknown')
    def test_visual_preparation_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);w=d/'fixture.whl'
            with zipfile.ZipFile(w,'w') as z:z.writestr('nudenet/320n.onnx',b'fixture only');z.writestr('../ignored',b'not extracted')
            meta=dict(wheel=w.name,sha256=hashlib.sha256(w.read_bytes()).hexdigest(),version='fixture',source='local-fixture',license='test')
            out,man=prepare(w,d/'visual',meta);self.assertEqual([x.name for x in out.iterdir()],['320n.onnx']);self.assertFalse((d/'ignored').exists());self.assertEqual(json.loads(man.read_text())['files']['320n.onnx'],hashlib.sha256(b'fixture only').hexdigest())
            w.write_bytes(b'changed');self.assertRaises(ValueError,prepare,w,d/'new',meta)
    def test_smoke_missing_no_fake_pass(self):
        from tools.smoke_models import run
        g=Guardian(dict(DEFAULT_CONFIG));self.assertTrue(all(x['status']=='NOT RUN' for x in run(g)))
if __name__=='__main__':unittest.main(verbosity=2)
