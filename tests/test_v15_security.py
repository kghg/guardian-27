"""Synthetic regression tests for V15; no user content."""
import io, json, socket, sys, threading, time, unittest
from pathlib import Path
from unittest.mock import patch
from http.client import HTTPConnection
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from secure_ipc import Channel
from provider_contract import Evidence,decide_bound

class TestV15(unittest.TestCase):
    def test_bound_block_not_downgraded(self):
        good=Evidence('image','block','c','p','local')
        stale=Evidence('image','allow','old','p','local')
        self.assertEqual(decide_bound(['image'],[stale,good],content_revision='c',policy_revision='p',trusted_providers={'local'}),'block')
        self.assertEqual(decide_bound(['image'],[stale],content_revision='c',policy_revision='p',trusted_providers={'local'}),'unknown')
    def test_read_body_total_deadline_and_limit(self):
        class Socket:
            def settimeout(self,x):pass
        class Slow:
            def read1(self,n):return b'x'
        h=object.__new__(server.Handler);h.connection=Socket();h.rfile=Slow()
        with patch('server.time.monotonic',side_effect=[0,1,2,9]):
            with self.assertRaises(socket.timeout):h._read_bounded_body(10)
        h.rfile=io.BytesIO(b'abcdef');self.assertEqual(h._read_bounded_body(4),b'abcd')
    def test_memory_canonical_exact_pixels(self):
        import cv2, numpy as np, base64
        from PIL import Image
        from guardian import Guardian
        from threading import Lock
        class Scanner:
            def scan_frames(self,frames,kind):
                self.frame=next(iter(frames)).copy();return {"decision":"allow","frames":1,"max_score":0.0}
        g=object.__new__(Guardian);g.cfg={'max_image_pixels':1000000};g.media=Scanner();g.has_detector=True;g.lock=Lock()
        for fmt in ('PNG','JPEG','WEBP','BMP'):
            source=Image.fromarray(np.arange(12*16*3,dtype=np.uint8).reshape(12,16,3));buf=io.BytesIO();source.save(buf,fmt)
            r=g._check_image_bytes(buf.getvalue());self.assertEqual(r['decision'],'allow')
            raw=base64.b64decode(r['render_data'].split(',',1)[1]);pixel=cv2.imdecode(np.frombuffer(raw,dtype=np.uint8),cv2.IMREAD_COLOR)
            self.assertTrue(np.array_equal(g.media.frame,pixel))
    def test_duplicate_headers_and_media_budget(self):
        class FakeG:
            policy_id='test'
            def check_image_bytes(self,data):raise AssertionError('overloaded decoder must not run')
        ch=Channel('test-only-012345678901234567890123456789')
        if True:  # isolated server fixture
            srv=server.BoundedHTTPServer(('127.0.0.1',0),server.Handler,config={'allowed_origins':[]},guardian=FakeG(),ipc=ch)
            thread=threading.Thread(target=srv.serve_forever,daemon=True);thread.start()
            try:
                with socket.create_connection(srv.server_address,timeout=3) as c:
                    c.sendall(b'POST /ipc/v2 HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/octet-stream\r\nContent-Type: application/octet-stream\r\nContent-Length: 1\r\n\r\nx')
                    self.assertIn(b'415',c.recv(4096).split(b'\r\n',1)[0])
                self.assertTrue(srv.media_slots.acquire(False));self.assertTrue(srv.media_slots.acquire(False))
                try:
                    wire=ch.pack('/check/image',b'x');c=HTTPConnection(*srv.server_address,timeout=3)
                    c.request('POST','/ipc/v2',wire,{'Content-Type':'application/octet-stream'});r=c.getresponse();result=json.loads(ch.open(wire[:12],r.read()));c.close()
                    self.assertEqual(result['decision'],'unknown');self.assertTrue(result['retryable']);self.assertEqual(result['policy_id'],'test')
                finally:srv.media_slots.release();srv.media_slots.release()
            finally:srv.shutdown();srv.server_close();thread.join(3)
if __name__=='__main__':unittest.main(verbosity=2)
