# -*- coding: utf-8 -*-
"""Rev N: a client that sends valid headers and then stalls must not hold an ingress slot for the old 8 seconds."""
import http.client, json, os, socket, sys, tempfile, threading, time, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
import server
from guardian import Guardian, DEFAULT_CONFIG


class BodyDeadlineTest(unittest.TestCase):
    def test_deadline_scales_with_size_and_is_capped(self):
        f = lambda n: min(server.BODY_SECONDS, server.BODY_BASE_SECONDS + n / server.BODY_MIN_RATE)
        self.assertLessEqual(f(100), 2.0)
        self.assertLessEqual(f(65536), 2.0)
        self.assertGreater(f(1024 * 1024), f(65536))
        self.assertEqual(f(64 * 1024 * 1024), server.BODY_SECONDS)

    def test_stalled_bodies_release_slots_quickly(self):
        tmp = tempfile.mkdtemp()
        cfg = dict(DEFAULT_CONFIG, semantic_required=False, token="t0k", blocklist="blocklist.example.txt", model="none.joblib",
                   events_log=os.path.join(tmp, "ev.jsonl"), review_csv=os.path.join(tmp, "r.csv"),
                   labeled_csv=os.path.join(tmp, "l.csv"), port=0)
        srv = server.BoundedHTTPServer(("127.0.0.1", 0), server.Handler, config=cfg, guardian=Guardian(cfg), allow_legacy_fixture=True)
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        port = srv.server_address[1]
        socks = []
        try:
            for _ in range(8):
                s = socket.create_connection(("127.0.0.1", port))
                s.sendall(b"POST /check/text HTTP/1.1\r\nHost: 127.0.0.1\r\nX-Guardian-Token: t0k\r\nContent-Type: application/json\r\nContent-Length: 100\r\n\r\n")
                socks.append(s)
            time.sleep(0.3)
            t0, ok = time.monotonic(), False
            while time.monotonic() - t0 < 4.0:
                c = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
                try:
                    c.request("POST", "/check/text", json.dumps({"text": "hello world", "kind": "post"}), {"X-Guardian-Token": "t0k"})
                    if c.getresponse().status == 200:
                        ok = True
                        break
                except OSError:
                    pass
                finally:
                    c.close()
                time.sleep(0.2)
            self.assertTrue(ok, "service did not recover within 4 s of eight stalled bodies")
            self.assertLess(time.monotonic() - t0, 3.0)
        finally:
            for s in socks:
                try: s.close()
                except OSError: pass
            srv.shutdown()
            srv.server_close()
            thread.join(3)
            self.assertFalse(thread.is_alive())


if __name__ == "__main__":
    unittest.main()
