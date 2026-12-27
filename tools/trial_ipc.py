"""Private disposable config and a real rules-only service. Invoked by try_rules.sh."""
from contextlib import closing
import http.client
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from guardian import load_config
from secure_ipc import Channel
from tools.init_config import create


def exchange(port, token):
    with closing(http.client.HTTPConnection("127.0.0.1", port, timeout=4)) as client:
        client.request("GET", "/health")
        with client.getresponse() as response:
            if response.status != 200:
                raise ValueError("health")
            session = json.loads(response.read(4096))["ipc_session"]
    channel = Channel(token, session)
    for route, body in (("/health", b""), ("/check/text", json.dumps({
        "texts": ["weather forecast", "توقعات الطقس"], "kind": "query"}).encode())):
        wire = channel.pack(route, body)
        with closing(http.client.HTTPConnection("127.0.0.1", port, timeout=4)) as client:
            client.request("POST", "/ipc/v2", wire, {"Content-Type": "application/octet-stream"})
            with client.getresponse() as response:
                if response.status != 200:
                    raise ValueError("encrypted request")
                reply = json.loads(channel.open(wire[:12], response.read(65536)))
        if route == "/health":
            if reply["profile"] != "rules-only" or reply["detector"] is not False:
                raise ValueError("profile")
        elif [r["decision"] for r in reply["results"]] != ["allow", "allow"]:
            raise ValueError("neutral text")


def trial(directory):
    st = directory.lstat()
    if directory.is_symlink() or st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise PermissionError("private directory required")
    path = create(directory / "trial.json", "rules-only")
    cfg = load_config(path)
    if not cfg.get("require_native_isolation", True) or cfg["host"] != "127.0.0.1":
        raise ValueError("isolation required")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        cfg["port"] = sock.getsockname()[1]
    path.write_text(json.dumps(cfg), encoding="utf8")
    process = subprocess.Popen([sys.executable, "-B", "run_rules.py", str(path)],
                               cwd=ROOT, stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               env={"PATH": "/usr/bin:/bin", "PYTHONNOUSERSITE": "1",
                                    "ORT_DISABLE_TELEMETRY": "1"})
    try:
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError("startup")
            try:
                exchange(cfg["port"], cfg["token"])
                return
            except ConnectionRefusedError:
                time.sleep(0.1)
        raise TimeoutError("startup")
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    signal.signal(signal.SIGHUP, signal.default_int_handler)
    try:
        trial(Path(sys.argv[1]))
    except Exception as exc:
        sys.exit("Trial stopped (" + type(exc).__name__ + "). See docs/troubleshooting.md")
