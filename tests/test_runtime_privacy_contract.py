"""Synthetic HTTP, retention and permission review boundaries."""
import contextlib
import http.client
import io
import json
from pathlib import Path
import secrets
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from guardian import DEFAULT_CONFIG, Guardian
from secure_ipc import Channel
from server import BoundedHTTPServer, Handler


class PrivacyContract(unittest.TestCase):
    def test_review_extension_access_before_changes(self):
        manifest = json.loads((ROOT / "extension/manifest.json").read_bytes())
        self.assertEqual(sorted(manifest["permissions"]), sorted([
            "storage", "tabs", "webNavigation", "alarms", "declarativeNetRequest", "scripting"
        ]))
        hosts = ["http://127.0.0.1/*", "*://search.brave.com/*", "*://search.yahoo.com/*"]
        hosts.extend("*://*." + domain + "/*" for domain in (
            "google.com", "google.co.il", "google.co.uk", "google.de", "google.fr",
            "bing.com", "duckduckgo.com", "x.com", "twitter.com", "reddit.com", "youtube.com"))
        self.assertCountEqual(manifest["host_permissions"], hosts)
        self.assertFalse(manifest.get("optional_permissions"))
        self.assertCountEqual(manifest["optional_host_permissions"], ["http://*/*", "https://*/*"])

    def test_event_fields_and_no_legacy_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "events.log"
            cfg = dict(DEFAULT_CONFIG, protection_profile="rules-only", events_log=str(dest),
                       log_review=True, blocklist=str(ROOT / "blocklist.example.txt"))
            engine = Guardian(cfg)
            marker = "synthetic-private-marker"
            engine._log_review(marker, None, 0.1)
            for _ in range(201):
                engine._event("text:query", "review", [marker] * 9)
            events = engine.recent_events()
            self.assertEqual(len(events), 200)
            self.assertTrue(all(set(e) == {"ts", "kind", "decision", "reason_count"}
                                and e["reason_count"] == 6 for e in events))
            self.assertNotIn(marker, json.dumps(events))
            self.assertFalse(dest.exists())

    def test_loopback_origin_and_health_disclosure(self):
        origin = "chrome-extension://" + "a" * 32
        token = secrets.token_urlsafe(32)
        cfg = dict(DEFAULT_CONFIG, token=token, allowed_origins=[origin])
        with BoundedHTTPServer(("127.0.0.1", 0), Handler, config=cfg, ipc=Channel(token)) as srv:
            thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.02})
            thread.start()
            try:
                def request(path, headers=()):
                    with contextlib.closing(http.client.HTTPConnection(*srv.server_address, timeout=4)) as client:
                        client.putrequest("GET", path)
                        for name, value in headers:
                            client.putheader(name, value)
                        client.endheaders()
                        with client.getresponse() as response:
                            return response.status, response.getheader("Access-Control-Allow-Origin"), response.read()

                capture = io.StringIO()
                with contextlib.redirect_stderr(capture):
                    for headers in ([], [("Origin", origin)]):
                        status, cors, body = request("/health", headers)
                        self.assertEqual(status, 200)
                        self.assertEqual(cors, origin if headers else None)
                        self.assertEqual(set(json.loads(body)), {"ok", "ipc_session"})
                        self.assertNotIn(token.encode(), body)
                    for headers in ([("Origin", "https://example.invalid")],
                                    [("Origin", origin)] * 2, [("Host", "localhost")]):
                        self.assertEqual(request("/health", headers)[:2], (403, None))
                    for route in ("/metrics", "/capabilities", "/events", "/synthetic-private-marker"):
                        self.assertEqual(request(route, [("X-Guardian-Token", token)])[0], 401)
                self.assertFalse(capture.getvalue(), "HTTP handler emitted diagnostic text")
            finally:
                srv.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
