# -*- coding: utf-8 -*-
"""اختبارات الخادم: Host/Origin/token + الأحداث.   تشغيل: python tests/test_server.py"""
import http.client, json, os, sys, tempfile, threading
from http.server import ThreadingHTTPServer
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
import server
from guardian import Guardian, DEFAULT_CONFIG

def main():
    tmp = tempfile.mkdtemp()
    cfg = dict(DEFAULT_CONFIG,semantic_required=False, token="t0k", blocklist="blocklist.example.txt", model="none.joblib",
               events_log=os.path.join(tmp, "ev.jsonl"), review_csv=os.path.join(tmp, "r.csv"),
               labeled_csv=os.path.join(tmp, "l.csv"), port=0)
    srv = server.BoundedHTTPServer(("127.0.0.1", 0), server.Handler, config=cfg, guardian=Guardian(cfg), allow_legacy_fixture=True)
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        port = srv.server_address[1]
        def req(method, path, body=None, headers=None):
            c = http.client.HTTPConnection("127.0.0.1", port)
            h = dict(headers or {})
            c.request(method, path, json.dumps(body) if body is not None else None, h)
            r = c.getresponse(); return r.status, json.loads(r.read() or b"{}")
        T = {"X-Guardian-Token": "t0k"}
        bad = 0
        def chk(name, cond):
            nonlocal bad
            if not cond: bad += 1; print("FAIL:", name)
        chk("health minimal without token", req("GET", "/health") == (200, {"ok": True}))
        chk("capabilities unauthorized", req("GET", "/capabilities")[0] == 401)
        chk("capabilities authenticated", req("GET", "/capabilities", None, T)[1].get("profile") == "local-ai")
        chk("post without token -> 401", req("POST", "/check/text", {"text": "hi"})[0] == 401)
        chk("rebinding Host -> 403", req("POST", "/check/text", {"text": "hi"}, dict(T, Host="evil.example"))[0] == 403)
        chk("web origin -> 403", req("POST", "/check/text", {"text": "hi"}, dict(T, Origin="https://evil.example"))[0] == 403)
        chk("block porn", req("POST", "/check/text", {"text": "porn", "kind": "post"}, T)[1].get("decision") == "block")
        chk("allow benign", req("POST", "/check/text", {"text": "hello world", "kind": "post"}, T)[1].get("decision") == "allow")
        req("POST", "/heartbeat", {"enabled": False}, T)
        ev = req("GET", "/events", None, T)[1]["events"]
        chk("disabled-extension event logged", any(e["kind"] == "extension-disabled" for e in ev))
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join(3)
    print("server tests problems:", bad); return 1 if bad else 0
if __name__ == "__main__":
    sys.exit(main())
