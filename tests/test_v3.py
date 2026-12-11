"""Safe regression tests; mock detector explicitly not evidence of classifier accuracy."""
import io, os, sys, unittest, tempfile, threading, http.client, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1])); os.chdir(Path(__file__).resolve().parents[1])
from guardian import Guardian, DEFAULT_CONFIG
from PIL import Image
import server
class Regression(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.g=Guardian(dict(DEFAULT_CONFIG,semantic_required=False,blocklist='blocklist.example.txt',model='none.joblib',token='test-only'))
 def test_neutral_context(self):
  for t in ('slave history','femboy crossdress','sissy dating','gay pride','🏳️‍🌈','sexual health education','hello mixed aб'):
   with self.subTest(t=t): self.assertEqual(self.g.check_text(t,'post')['decision'],'allow')
 def test_explicit_rule(self): self.assertEqual(self.g.check_text('porn','post')['decision'],'block')
 def test_oversize(self): self.assertEqual(self.g.check_text('a'*10001)['decision'],'unknown')
 def test_missing_detector(self):
  before=self.g.has_detector;self.g.has_detector=False
  try:self.assertEqual(self.g.check_image_bytes(b'not image')['decision'],'unknown')
  finally:self.g.has_detector=before
 def test_animated_webp_or_gif(self):
  a=Image.new('RGB',(8,8),'red');b=Image.new('RGB',(8,8),'blue');buf=io.BytesIO();a.save(buf,format='GIF',save_all=True,append_images=[b],duration=100,loop=0)
  self.assertEqual(self.g._check_image_bytes(buf.getvalue())['decision'],'unknown')
 def test_exact_render_contract_mock(self):
  import base64
  a=Image.new('RGB',(8,8),'blue');buf=io.BytesIO();a.save(buf,format='PNG')
  old=self.g._scan_canonical_png;self.g._scan_canonical_png=lambda p: {'decision':'allow','reasons':[]} # MOCK only
  try:
   r=self.g._check_image_bytes(buf.getvalue());self.assertEqual(r['decision'],'allow');self.assertEqual(Image.open(io.BytesIO(base64.b64decode(r['render_data'].split(',')[1]))).getpixel((0,0)),(0,0,255))
  finally:self.g._scan_canonical_png=old
 def test_privacy_bounded_events(self):
  for _ in range(210):self.g._event('test','block',['rule:PRIVATE_SENTINEL'])
  self.assertEqual(len(self.g.recent_events()),200);self.assertNotIn('PRIVATE_SENTINEL',json.dumps(self.g.recent_events()))
 def test_feedback_disabled(self):
  with self.assertRaises(PermissionError): self.g.add_feedback('neutral',0)
 def test_url_validation(self):
  for u in ('file:///tmp/test','https://[invalid','https://example.test:99999'):
   self.assertEqual(self.g.check_url(u)['decision'],'unknown')
 def test_http_validation(self):
  srv=server.BoundedHTTPServer(('127.0.0.1',0),server.Handler,config=self.g.cfg,guardian=self.g,allow_legacy_fixture=True);th=threading.Thread(target=srv.serve_forever,daemon=True);th.start()
  def req(method,path,body=None,**h):
   c=http.client.HTTPConnection('127.0.0.1',srv.server_address[1],timeout=5)
   try:c.request(method,path,None if body is None else json.dumps(body),{'X-Guardian-Token':'test-only',**h});r=c.getresponse();r.read();return r.status
   finally:c.close()
  try:
   self.assertEqual(req('OPTIONS','/check/text',Host='evil.test'),403)
   self.assertEqual(req('GET','/health',Origin='https://evil.test'),403)
   self.assertEqual(req('POST','/check/text',{'texts':['a']*17}),400)
   self.assertEqual(req('POST','/check/text',[]),400)
   self.assertEqual(req('POST','/feedback',{'text':'neutral','label':0}),403)
  finally:srv.shutdown();srv.server_close();th.join()
if __name__=='__main__':unittest.main(verbosity=2)
