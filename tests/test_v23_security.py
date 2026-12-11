import http.client
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from strict_json import loads
from guardian import load_config
from secure_ipc import Channel
from server import BoundedHTTPServer, Handler


class TrustBoundaryTests(unittest.TestCase):
    def test_strict_json(self):
        for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}',
                    b'{"x":1e999}', b'['*2000+b']'*2000):
            with self.subTest(length=len(raw)), self.assertRaises(ValueError):
                loads(raw)
        self.assertEqual(loads(b'{"x":true,"y":1.5}'), {"x": True, "y": 1.5})

    def test_configuration_no_implicit_boolean_or_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'config.json'
            cfg = load_config(p)
            for bad in (0, 'false', None):
                p.write_text(json.dumps(dict(cfg, require_native_isolation=bad)))
                with self.assertRaises(ValueError):
                    load_config(p)
            p.write_text(json.dumps(cfg)[:-1]+',"strict":false}')
            with self.assertRaises(ValueError):
                load_config(p)
            p.write_text(json.dumps(cfg))
            self.assertEqual(load_config(p)['token'], cfg['token'])
            if os.name == 'posix':
                os.link(p, Path(tmp)/'other')
                with self.assertRaises(ValueError):
                    load_config(p)

    def test_encrypted_http_rejects_ambiguous_payloads(self):
        class Fixture:
            policy_id = 'fixture'
            def heartbeat(self, enabled):
                return {'ok': enabled}
        channel = Channel('test-only-secret-0123456789abcdef')
        srv = BoundedHTTPServer(('127.0.0.1', 0), Handler, config={}, guardian=Fixture(), ipc=channel)
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        try:
            for payload, expected in ((b'{"enabled":true,"enabled":false}', 400),
                                      (b'{"enabled":"false"}', 400),
                                      (b'{"enabled":NaN}', 400),
                                      (b'{"enabled":true}', 200)):
                wire = channel.pack('/heartbeat', payload)
                conn = http.client.HTTPConnection(*srv.server_address, timeout=3)
                try:
                    conn.request('POST', '/ipc/v2', wire, {'Content-Type':'application/octet-stream'})
                    response = conn.getresponse()
                    self.assertEqual(response.status, expected)
                    channel.open(wire[:12], response.read())
                finally:
                    conn.close()
        finally:
            srv.shutdown(); srv.server_close(); thread.join(3)
