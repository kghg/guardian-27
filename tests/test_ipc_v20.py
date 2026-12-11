import http.client
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from secure_ipc import Channel
from guardian import load_config
from process_lock import exclusive_lock

class SessionAndLockTests(unittest.TestCase):
    def test_restart_keys(self):
        secret = 'fixture-secret-012345678901234567890123456789'
        first, second = Channel(secret), Channel(secret)
        self.assertNotEqual(first.session, second.session)
        client = Channel(secret, first.session)
        wire = client.pack('/health')
        first.unpack(wire)
        with self.assertRaises(Exception): first.unpack(wire)
        with self.assertRaises(Exception): second.unpack(wire)
        third = Channel(secret, second.session)
        second.unpack(third.pack('/health'))

    @unittest.skipUnless(sys.platform == 'linux', 'Linux real isolated server')
    def test_actual_restart_rejects_previous_ciphertext(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'config.json'; cfg = load_config(path)
            with socket.socket() as sock:
                sock.bind(('127.0.0.1',0)); cfg['port'] = sock.getsockname()[1]
            path.write_text(json.dumps(cfg))
            def call(method, route, body=None):
                c=http.client.HTTPConnection('127.0.0.1',cfg['port'],timeout=3)
                try:
                    c.request(method,route,body,{'Content-Type':'application/octet-stream'} if body is not None else {})
                    r=c.getresponse();return r.status,r.read()
                finally:c.close()
            def launch():
                proc=subprocess.Popen([sys.executable,'-u','server.py',str(path)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                try:
                    for _ in range(80):
                        if proc.poll() is not None:raise RuntimeError('server exited')
                        try:
                            status,raw=call('GET','/health');assert status==200
                            return proc,json.loads(raw)['ipc_session']
                        except OSError:time.sleep(.05)
                    raise RuntimeError('startup deadline')
                except BaseException:
                    proc.kill();proc.wait();raise
            first,s1=launch()
            try:
                client=Channel(cfg['token'],s1); wire=client.pack('/health')
                self.assertEqual(call('POST','/ipc/v2',wire)[0],200)
                self.assertEqual(call('POST','/ipc/v2',wire)[0],401)
            finally:first.terminate();first.wait(timeout=5)
            second,s2=launch()
            try:
                self.assertNotEqual(s1,s2)
                self.assertEqual(call('POST','/ipc/v2',wire)[0],401)
                new=Channel(cfg['token'],s2).pack('/health')
                self.assertEqual(call('POST','/ipc/v2',new)[0],200)
                self.assertEqual(call('POST','/ipc/v1',new)[0],401)
            finally:second.terminate();second.wait(timeout=5)

    @unittest.skipUnless(os.name == 'posix', 'POSIX process lock test')
    def test_os_releases_lock_after_kill(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'activation.lock'
            code='from process_lock import exclusive_lock;import sys,time\nwith exclusive_lock(sys.argv[1]):\n print("ready",flush=True);time.sleep(30)'
            proc=subprocess.Popen([sys.executable,'-c',code,str(path)],cwd=ROOT,stdout=subprocess.PIPE,text=True)
            try:
                self.assertEqual(proc.stdout.readline().strip(),'ready')
                with self.assertRaises(OSError):
                    with exclusive_lock(path):pass
            finally:proc.kill();proc.wait(timeout=5);proc.stdout.close()
            with exclusive_lock(path):self.assertTrue(path.exists())
            with exclusive_lock(path):pass

if __name__=='__main__':unittest.main(verbosity=2)
