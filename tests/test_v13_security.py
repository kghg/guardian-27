"""Synthetic, local security regressions. No real user browsing or content."""
import os,sys,tempfile,subprocess,unittest,json,socket,http.client,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.chdir(ROOT)
from guardian import load_config, Guardian, DEFAULT_CONFIG
from secure_ipc import Channel
class Security(unittest.TestCase):
 def test_config_private_and_symlink(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'config';c=load_config(p);self.assertGreaterEqual(len(c['token']),32)
   if os.name=='posix':
    self.assertEqual(p.stat().st_mode&0o777,0o600);p.chmod(0o644);self.assertRaises(PermissionError,load_config,p);p.chmod(0o600)
    link=Path(d)/'link';link.symlink_to(p);self.assertRaises(OSError,load_config,link)
   p.write_text('{}');self.assertRaises(ValueError,load_config,p)
 def test_unsafe_loader_rejected(self):
  self.assertRaises(ValueError,Guardian,dict(DEFAULT_CONFIG,trusted_local_model=True))
 @unittest.skipUnless(sys.platform=='linux','Linux kernel-specific')
 def test_native_and_child_denied(self):
  code='''import socket,subprocess,sys,ctypes,errno
from native_egress import install
install()
lib=ctypes.CDLL(None,use_errno=True)
assert lib.socket(2,2,0)==-1 and ctypes.get_errno()==errno.EPERM
for call in (lambda:socket.socket().connect(('127.0.0.1',1)),lambda:socket.socket().bind(('127.0.0.1',0)),lambda:socket.socket(socket.AF_UNIX)):
 try:call()
 except PermissionError:pass
 else:raise AssertionError('kernel did not deny')
r=subprocess.run([sys.executable,'-c',"import socket; socket.socket().connect(('127.0.0.1',1))"],capture_output=True);assert b'PermissionError' in r.stderr
'''
  r=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,timeout=15);self.assertEqual(r.returncode,0,r.stderr)
 @unittest.skipUnless(sys.platform=='linux','Linux kernel-specific')
 def test_real_isolated_http(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'config';cfg=load_config(p);s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close();cfg.update(port=port,allowed_origins=['chrome-extension://'+'a'*32]);p.write_text(json.dumps(cfg))
   channel=Channel(cfg['token']);proc=subprocess.Popen([sys.executable,'-u','server.py',str(p)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
   def req(body,origin=None,extra=None):
    h={'Content-Type':'application/octet-stream'};h.update(extra or {})
    if origin:h['Origin']=origin
    c=http.client.HTTPConnection('127.0.0.1',port,timeout=2)
    try:
     c.request('GET','/health');hello=c.getresponse();session=json.loads(hello.read())['ipc_session'];client=Channel(cfg['token'],session);wire=client.pack('/check/text',json.dumps(body).encode());c.request('POST','/ipc/v2',wire,h);r=c.getresponse();data=r.read();return r.status,json.loads(client.open(wire[:12],data) if r.getheader('Content-Type')=='application/octet-stream' else data),dict(r.getheaders())
    finally:c.close()
   try:
    for _ in range(60):
     if proc.poll() is not None:self.fail('runtime stopped')
     try:
      result=req({'text':'neutral weather','kind':'post'});break
     except OSError:time.sleep(.05)
    else:self.fail('server not ready')
    self.assertEqual(result[0],200);self.assertEqual(result[1]['decision'],'allow')
    self.assertEqual(req({'text':'neutral'},'chrome-extension://'+'b'*32)[0],403)
    self.assertEqual(req({'text':'neutral'},'chrome-extension://'+'a'*32)[0],200)
    self.assertEqual(req({'text':'neutral'},'https://example.invalid')[0],403)
    self.assertEqual(req({'text':'x'*10001})[0],400);self.assertEqual(req({'text':'x','kind':'bad'})[0],400)
    self.assertEqual(req({'text':'x'},extra={'Transfer-Encoding':'chunked'})[0],400)
    self.assertEqual(req({'text':'x'},extra={'Host':'example.invalid'})[0],403)
    # Exercise the exact WebCrypto implementation over a real loopback server.
    js="""const fs=require('fs'),vm=require('vm');globalThis.crypto=require('crypto').webcrypto;vm.runInThisContext(fs.readFileSync('extension/secure_ipc.js','utf8'));const cfg=JSON.parse(fs.readFileSync(0,'utf8'));(async()=>{const r=await GuardianIPC.request(cfg.url,cfg.secret,'/check/text',{text:'neutral weather',kind:'post'});if(r.decision!=='allow')throw Error('interop');console.log('JS/Python authenticated IPC PASS')})().catch(()=>process.exitCode=1)"""
    node=subprocess.run(['node','-e',js],input=json.dumps({'url':'http://127.0.0.1:'+str(port),'secret':cfg['token']}),capture_output=True,text=True,timeout=12);self.assertEqual(node.returncode,0,node.stderr);print(node.stdout.strip())
    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=2)
    try:
     conn.request('POST','/check/text',b'{}',{'X-Guardian-Token':cfg['token']});r=conn.getresponse();self.assertEqual(r.status,401);r.read()
    finally:conn.close()
   finally:
    proc.terminate();out,err=proc.communicate(timeout=5)
 def test_encrypted_channel_tampering_and_replay(self):
  c=Channel('test-only-secret-0123456789abcdefghijkl');wire=c.pack('/check/text',b'{"text":"neutral sentinel"}')
  self.assertNotIn(b'neutral sentinel',wire);self.assertNotIn(b'test-only-secret',wire)
  route,body,nonce=c.unpack(wire);self.assertEqual(route,'/check/text');self.assertIn(b'neutral sentinel',body)
  self.assertRaises(ValueError,c.unpack,wire)
  new=c.pack('/check/text',b'{}');changed=new[:-1]+bytes([new[-1]^1]);self.assertRaises(Exception,c.unpack,changed)
  response=c.seal(nonce,b'{"decision":"allow"}');self.assertEqual(c.open(nonce,response),b'{"decision":"allow"}');self.assertRaises(Exception,c.open,new[:12],response)
  self.assertRaises(Exception,Channel('another-test-secret-0123456789abcdef').unpack,new)
 def test_manifest_no_publisher_permissions(self):
  m=json.loads((ROOT/'extension/manifest.json').read_text());self.assertFalse(any(s.startswith('https://') for s in m['host_permissions']));self.assertIn('connect-src http://127.0.0.1:* data:',m['content_security_policy']['extension_pages'])
if __name__=='__main__':unittest.main(verbosity=2)
