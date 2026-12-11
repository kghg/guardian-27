#!/usr/bin/env python3
"""Loopback-only authenticated encrypted IPC. Production uses /ipc/v2.
Plain HTTP health returns only a minimal liveness signal. Legacy Handler paths
are exercised in isolated unit fixtures, not enabled by the production launcher.
"""
import base64
import hmac
import json
import sys
import re
import threading
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from guardian import Guardian, load_config
from strict_json import loads as strict_loads

MAX_JSON = 2 * 1024 * 1024
MAX_IMAGE = 12 * 1024 * 1024
MAX_RESPONSE = 24 * 1024 * 1024 - 64
BODY_SECONDS = 8
BODY_BASE_SECONDS = 1.5
BODY_MIN_RATE = 256 * 1024  # bytes/second floor after the base allowance
HEADER_SECONDS = 1.5


class Handler(BaseHTTPRequestHandler):
    server_version = "Guardian/1.0"

    def log_message(self, fmt, *args):  # لا نكتب عناوين/محتوى في سجل الطرفية
        pass

    # ---------- أدوات
    def _origin_ok(self):
        origins=self.headers.get_all("Origin",[])
        return len(origins)==0 or (len(origins)==1 and origins[0] in self.server.config.get("allowed_origins",[]))

    def _host_ok(self):  # يمنع DNS-rebinding: لا نخدم إلا الأسماء المحلية
        hosts=self.headers.get_all("Host",[])
        if len(hosts)!=1:return False
        h=hosts[0].lower()
        return re.fullmatch(r"(?:127\.0\.0\.1|localhost|\[::1\])(?::[0-9]{1,5})?", h) is not None

    def _cors(self):
        o = self.headers.get("Origin")
        if o and self._origin_ok() and self._host_ok():
            self.send_header("Access-Control-Allow-Origin", o)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Headers", "content-type" if self.server.ipc is not None else "content-type, x-guardian-token")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Private-Network", "true")

    def _send(self, code, obj):
        self.close_connection=True
        if code==200 and self.path.startswith("/check/") and isinstance(obj,dict):obj=dict(obj,policy_id=self.server.guardian.policy_id)
        body = json.dumps(obj, ensure_ascii=False).encode()
        if len(body) > MAX_RESPONSE:
            code, body = 413, b'{"error":"response budget"}'
        encrypted = getattr(self,"ipc_nonce",None) is not None
        if encrypted:body=self.server.ipc.seal(self.ipc_nonce,body)
        self.send_response(code)
        self.send_header("Content-Type", "application/octet-stream" if encrypted else "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if code == 503:
            self.send_header("Retry-After", "1")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-site")
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _auth(self):
        if self.server.ipc is not None:return getattr(self,"ipc_nonce",None) is not None
        if not self.server.allow_legacy_fixture:
            return False
        tok = self.headers.get("X-Guardian-Token", "")
        return hmac.compare_digest(tok.encode(), self.server.config["token"].encode())

    def _limit(self):
        return MAX_IMAGE if self.path=="/check/image" else 4*1024*1024 if self.path in ("/check/temporal","/check/video","/check/audio") else MAX_JSON

    def parse_request(self):
        try: return super().parse_request()
        finally:
            watchdog = getattr(self, "header_watchdog", None)
            if watchdog: watchdog.cancel()

    def handle_one_request(self):
        def expire():
            try: self.connection.shutdown(socket.SHUT_RDWR)
            except OSError: pass
        self.header_watchdog = threading.Timer(HEADER_SECONDS, expire)
        self.header_watchdog.daemon = True
        self.header_watchdog.start()
        try: return super().handle_one_request()
        finally: self.header_watchdog.cancel()

    # ---------- طرق HTTP
    def do_OPTIONS(self):
        self.send_response(204 if self._host_ok() and self._origin_ok() else 403)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if not self._host_ok() or not self._origin_ok():
            return self._send(403, {"error": "host or origin not allowed"})
        if self.server.ipc is not None and not self._auth() and self.path!="/health":return self._send(401,{"error":"encrypted IPC required"})
        if self.path == "/health":
            if not self._auth():
                return self._send(200, {"ok": True, **({"ipc_session": self.server.ipc.session} if self.server.ipc is not None else {})})
            return self._send(200, {"ok": True, "ml": self.server.guardian.model is not None, "detector": self.server.guardian.has_detector,
                                    "domains": len(self.server.guardian.expanded_domains) + sum(d not in self.server.guardian.expanded_domains for d in self.server.guardian.domains), "semantic": self.server.guardian.semantic is not None, "speech": self.server.guardian.speech is not None, "acoustic": self.server.guardian.acoustic is not None, "temporal": bool(self.server.guardian.cfg.get("temporal_enabled")), "profile": self.server.guardian.cfg["protection_profile"], "policy_id": self.server.guardian.policy_id, "protection": "degraded" if not self.server.guardian.has_detector or self.server.guardian.semantic is None else "partial"})
        if self.path == "/capabilities":
            if not self._auth():return self._send(401,{"error":"bad token"})
            from profiles import describe
            return self._send(200,describe(self.server.guardian))
        if self.path == "/metrics":
            if not self._auth():return self._send(401,{"error":"bad token"})
            return self._send(200,{"metrics":self.server.guardian.metrics.report(),"cache":self.server.guardian.decisions.summary(),"media_cache":self.server.guardian.media_decisions.summary(),"policy_id":self.server.guardian.policy_id})
        if self.path.startswith("/events"):
            if not self._auth():
                return self._send(401, {"error": "bad token"})
            return self._send(200, {"events": self.server.guardian.recent_events()})
        self._send(404, {"error": "not found"})

    def _read_bounded_body(self, n):
        # Deadline scales with size: ~1.5 s base + 256 KiB/s floor, capped at BODY_SECONDS. A client that sends valid
        # headers and then stalls holds an ingress slot for at most ~1.75 s for text/IPC bodies (was up to 8 s).
        deadline = time.monotonic() + min(BODY_SECONDS, BODY_BASE_SECONDS + n / BODY_MIN_RATE)
        chunks = bytearray()
        while len(chunks) < n:
            remaining = deadline - time.monotonic()
            if remaining <= 0: raise socket.timeout('body deadline')
            self.connection.settimeout(min(5, remaining))
            part = self.rfile.read1(min(65536, n - len(chunks)))
            if not part: break
            chunks.extend(part)
        self.connection.settimeout(5)
        return bytes(chunks)

    def do_POST(self):
        if not self._host_ok():
            return self._send(403, {"error": "host not allowed"})
        if not self._origin_ok():  # يمنع أي موقع ويب عادي من استخدام الخادم
            return self._send(403, {"error": "origin not allowed"})
        if self.server.ipc is not None and self.path!="/ipc/v2":return self._send(401,{"error":"encrypted IPC required"})
        if self.server.ipc is not None and self.headers.get_all("Content-Type",[])!=["application/octet-stream"]:return self._send(415,{"error":"binary envelope required"})
        if self.server.ipc is None and not self._auth():
            return self._send(401, {"error": "bad token"})
        try:
            lengths = self.headers.get_all("Content-Length", [])
            if self.headers.get_all("Transfer-Encoding") or len(lengths)!=1 or not re.fullmatch(r"[0-9]{1,9}",lengths[0]):
                return self._send(400, {"error":"invalid framing"})
            n = int(lengths[0])
        except ValueError:
            return self._send(400, {"error": "bad length"})
        limit = (12*1024*1024+1024) if self.server.ipc is not None else self._limit()
        if n <= 0 or n > limit:
            return self._send(413, {"error": "bad size"})
        try:
            # Reading/authenticating an untrusted body has its own admission budget.
            if not self.server.ingress_slots.acquire(blocking=False):
                return self._send(503, {"error": "busy", "retryable": True})
            try:
                raw = self._read_bounded_body(n)
                if len(raw) != n:
                    return self._send(400, {"error": "incomplete body"})
                if self.server.ipc is not None:
                    try:self.path,raw,self.ipc_nonce=self.server.ipc.unpack(raw)
                    except Exception:return self._send(401,{"error":"invalid encrypted request"})
                    if self.path in ("/health","/capabilities","/metrics","/events"):return self.do_GET()
                    if not 0<len(raw)<=self._limit():return self._send(413,{"error":"bad size"})
            finally:
                self.server.ingress_slots.release()
            if self.path in ("/check/audio", "/check/video", "/check/temporal", "/check/image"):
                if not self.server.media_slots.acquire(blocking=False):
                    return self._send(200, {"decision":"unknown", "reasons":["busy"], "retryable":True})
                try:
                    if self.path == "/check/audio": result = self.server.guardian.check_browser_audio(raw)
                    elif self.path == "/check/video": result = self.server.guardian.check_browser_video(raw)
                    elif self.path == "/check/temporal": result = self.server.guardian.check_temporal_bytes(raw)
                    else:
                        if raw[:1] == b"{": raw = base64.b64decode(strict_loads(raw)["base64"], validate=True)
                        result = self.server.guardian.check_image_bytes(raw)
                    return self._send(200, result)
                finally: self.server.media_slots.release()
            # Media work uses independent slots above; authenticated JSON work is bounded separately.
            if not self.server.work_slots.acquire(blocking=False):
                return self._send(503, {"error": "busy", "retryable": True})
            try:
                return self._dispatch_json(raw)
            finally:
                self.server.work_slots.release()
        except (ValueError, TypeError, KeyError, socket.timeout):
            return self._send(400, {"error": "invalid input"})
        except Exception as e:  # لا نسرّب تفاصيل داخلية
            self._send(500, {"error": "internal failure"})

    def _dispatch_json(self, raw):
        data = strict_loads(raw)
        if not isinstance(data, dict):
            return self._send(400, {"error": "invalid payload"})
        if self.path == "/check/search-redirect":
            from search_redirect import check
            return self._send(200, {"decision": "redirect" if check(data.get("query"),data.get("terms")) else "allow"})
        if self.path == "/check/text":
            kind = data.get("kind", "query")
            if kind not in ("query","chat","page","post"): return self._send(400,{"error":"invalid kind"})
            if "texts" in data:
                texts = data["texts"]
                if not isinstance(texts, list) or len(texts) > 16 or any(not isinstance(t, str) or len(t) > 10000 for t in texts) or sum(map(len, texts)) > 20000:
                    return self._send(400, {"error": "invalid batch"})
                return self._send(200, {"results": [self.server.guardian.check_api_text(t, kind) for t in texts]})
            text=data.get("text", "")
            if not isinstance(text,str) or len(text)>10000:return self._send(400,{"error":"invalid text"})
            return self._send(200, self.server.guardian.check_api_text(text, kind))
        if self.path == "/check/url":
            url=data.get("url", "")
            if not isinstance(url,str) or len(url)>16384:return self._send(400,{"error":"invalid url"})
            return self._send(200, self.server.guardian.check_url(url))
        if self.path == "/heartbeat":
            enabled = data.get("enabled", True)
            if type(enabled) is not bool:
                return self._send(400, {"error": "invalid heartbeat"})
            return self._send(200, self.server.guardian.heartbeat(enabled))
        if self.path == "/feedback":
            return self._send(403, {"error": "feedback disabled"})
        self._send(404, {"error": "not found"})


class BoundedHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 32
    def __init__(self, address, handler, *, config, guardian=None, ipc=None,
                 allow_legacy_fixture=False):
        self.config = dict(config)
        self.guardian = guardian
        self.ipc = ipc
        self.allow_legacy_fixture = allow_legacy_fixture
        self.media_slots = threading.BoundedSemaphore(2)
        # Connection/header admission, untrusted body reads, and authenticated work
        # are separate. Caps are intentionally finite, not an unbounded executor.
        self.slots = threading.BoundedSemaphore(32)
        self.ingress_slots = threading.BoundedSemaphore(8)
        self.work_slots = threading.BoundedSemaphore(6)
        super().__init__(address, handler)
    def handle_error(self, request, client_address):
        # Socketserver's default traceback can expose exception data and paths.
        # No request contents or raw exception messages are written to stderr.
        return

    def get_request(self):
        sock, addr = super().get_request()
        sock.settimeout(5)
        return sock, addr
    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            # Short, constant response. Never spend the accept loop on a slow peer.
            try:
                request.settimeout(0.05)
                request.sendall(b"HTTP/1.1 503 Service Unavailable\r\nContent-Length: 0\r\nConnection: close\r\nRetry-After: 1\r\n\r\n")
            except OSError:
                pass
            finally:
                self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self.slots.release()
            raise
    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()

def main(profile=None):
    import os
    os.umask(0o077)
    config = load_config(sys.argv[1] if len(sys.argv) > 1 else "guardian_config.json")
    if profile is not None: config = dict(config, protection_profile=profile)
    if config["host"] != "127.0.0.1":
        raise ValueError("Only IPv4 loopback is supported")
    if type(config["port"]) is not int or not 1<=config["port"]<=65535: raise ValueError("invalid port")
    if config.get("require_signed_models") is not True:raise ValueError("signed models required")
    srv = BoundedHTTPServer((config["host"], config["port"]), Handler, config=config)
    try:
        if config.get("require_native_isolation", True):
            from native_egress import install
            install()
        else:
            print("WARNING: native network isolation not enforced; development only",flush=True)
        from secure_ipc import Channel
        srv.ipc = Channel(config["token"])
        srv.guardian = Guardian(config)
    except BaseException:
        srv.server_close()
        raise
    print(f"[guardian] http://{config['host']}:{config['port']}   token stored in local configuration")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
