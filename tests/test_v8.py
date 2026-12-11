import sys,os,unittest,tempfile,subprocess,json,threading,http.client,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.chdir(ROOT)
from search_redirect import check,compiled
from guardian import Guardian,DEFAULT_CONFIG,load_config
import server
class V8(unittest.TestCase):
 def test_redirect_variants(self):
  names=['neutral sentinel','كلمة محايدة','בדיקה','markername']
  for q in ['neutral sentinel','NEUTRAL SENTINEL','nеutrаl sentinel','n\u200beutral sentinel','n e u t r a l sentinel','neutralll sentinel','neutal sentinel','neutral-sentinel','%6eeutral sentinel','n3utral sentinel','كَلِمَة محايدة','בדיקה',base64.b64encode(b'markername').decode(),'znexreanzr','markername guide']:
   with self.subTest(q=q):self.assertTrue(check(q,names))
 def test_no_match(self):
  for q in ['weather forecast','neutral','sentinel','marker','a neutral idea','markernameextra','ordinary query']:
   self.assertFalse(check(q,['neutral sentinel','markername']))
 def test_limits(self):
  for q,t in [('a'*2049,['word']),('normal',['word']*257),('x',['!']),('x',[123])]:
   with self.assertRaises(ValueError):check(q,t)
 def test_new_config(self):
  with tempfile.TemporaryDirectory() as d:
   self.assertEqual(load_config(str(Path(d)/'cfg.json'))['protection_profile'],'rules-only')
 def test_no_ai_imports(self):
  code='''import sys
from guardian import Guardian,DEFAULT_CONFIG
g=Guardian(dict(DEFAULT_CONFIG,protection_profile='rules-only'))
assert not any(x in sys.modules for x in ('local_models','media_scan','numpy','onnxruntime','torch','joblib'))
assert g.check_image_bytes(b'x')['decision']=='unknown'
assert g.check_api_text('neutral forecast','post')['decision']=='allow'
'''
  r=subprocess.run([sys.executable,'-S','-c',code],capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stderr)
 def test_http_redirect_local(self):
  g=Guardian(dict(DEFAULT_CONFIG,protection_profile='rules-only',token='test-token'))
  srv=server.BoundedHTTPServer(('127.0.0.1',0),server.Handler,config=g.cfg,guardian=g,allow_legacy_fixture=True);threading.Thread(target=srv.serve_forever,daemon=True).start()
  def req(query,terms,token='test-token',origin=None):
   c=http.client.HTTPConnection('127.0.0.1',srv.server_port,timeout=5);h={'X-Guardian-Token':token};
   if origin:h['Origin']=origin
   try:
    c.request('POST','/check/search-redirect',json.dumps({'query':query,'terms':terms}),h);r=c.getresponse();return r.status,json.loads(r.read())
   finally:c.close()
  try:
   self.assertEqual(req('n3utral sentinel',['neutral sentinel'])[1]['decision'],'redirect');self.assertEqual(req('weather',['neutral sentinel'])[1]['decision'],'allow');self.assertEqual(req('weather',[],token='bad')[0],401);self.assertEqual(req('weather',[],origin='https://example.invalid')[0],403);self.assertEqual(req('a'*2049,['word'])[0],400)
  finally:srv.shutdown();srv.server_close()
if __name__=='__main__':unittest.main(verbosity=2)
