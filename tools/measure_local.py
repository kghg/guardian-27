"""Synthetic IPC measurements. Run once per mode with loopback only on Linux."""
import hashlib
import http.client
import io
import json
import os
from pathlib import Path
import resource
import socket
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
MODES = ("rules-only", "320n-s2", "dual")
TEXT = {
    "ar": ["علامة تجريبية", "عَلامة تجريبية", "هذه علامة تجريبية",
           "علامة المرور", "وصفة الخبز", "الطب الرياضي", "زيارة المتحف", "طقس اليوم"],
    "en": ["violet marker", "VIOLET MARKER", "a violet marker",
           "violet flowers", "bread recipe", "sports medicine", "museum visit", "weather today"],
    "arabizi": ["3alamet tajriba", "3ALAMET TAJRIBA", "hay 3alamet tajriba",
                "3alamet el moroor", "khebz", "teb riyadi", "mat7af", "ta2s el yom"],
    "he": ["סימן ניסוי", "סימן  ניסוי", "זה סימן ניסוי",
           "סימן דרך", "מתכון ללחם", "רפואת ספורט", "ביקור במוזיאון", "מזג אוויר"],
}


def summarize(rows):
    counts = dict(tp=0, tn=0, fp=0, fn=0, unknown=0)
    for _, expected, actual, _, _ in rows:
        key = {"allow": "tn" if expected == "allow" else "fn",
               "block": "tp" if expected == "block" else "fp"}.get(actual, "unknown")
        counts[key] += 1
    return dict(counts, median_us=statistics.median(row[-1] for row in rows))


def request(cfg, route, body=b""):
    from secure_ipc import Channel
    conn = http.client.HTTPConnection("127.0.0.1", cfg["port"], timeout=180)
    try:
        conn.request("GET", "/health")
        session = json.loads(conn.getresponse().read())["ipc_session"]
        channel = Channel(cfg["token"], session)
        wire = channel.pack(route, body)
        conn.request("POST", "/ipc/v2", wire, {"Content-Type": "application/octet-stream"})
        reply = conn.getresponse()
        if reply.status != 200:
            raise RuntimeError(f"request failed HTTP {reply.status}")
        return json.loads(channel.open(wire[:12], reply.read()))
    finally:
        conn.close()


def media(directory):
    from PIL import Image
    for fmt in ("PNG", "GIF"):
        buf = io.BytesIO()
        extra = {} if fmt == "PNG" else dict(save_all=True, duration=100, loop=0,
                                              append_images=[Image.new("RGB", (64, 64), "green")])
        Image.new("RGB", (64, 64), "blue").save(buf, format=fmt, **extra)
        yield fmt, "/check/image", buf.getvalue()
    colors = ("red", "green", "blue", "yellow", "cyan", "magenta")
    for name, color, seconds in [("60s", "blue", 60)] + [
            ("clip" + str(i), color, 10) for i, color in enumerate(colors)]:
        path = directory / (name + ".mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        f"color={color}:s=64x64:r=1:d={seconds}", "-c:v", "libx264",
                        "-threads", "1", str(path)], check=True, timeout=20)
        yield name, "/check/video", path.read_bytes()


def measure(cfg, directory, visual):
    result = {}
    for kind in ("query", "page"):
        for lang, phrases in TEXT.items():
            rows = []
            for i, text in enumerate(phrases):
                data = json.dumps(dict(text=text, kind=kind)).encode()
                start = time.perf_counter_ns()
                reply = request(cfg, "/check/text", data)
                rows.append([i, "block" if i < 3 else "allow", reply["decision"],
                             reply.get("score"), (time.perf_counter_ns() - start) // 1000])
            result[kind + "_" + lang] = dict(rows=rows, **summarize(rows))
    if visual:
        for name, route, data in media(directory):
            start = time.perf_counter_ns()
            reply = request(cfg, route, data)
            result[name] = dict(ms=round((time.perf_counter_ns() - start) / 1e6, 2),
                                decision=reply["decision"], render=bool(reply.get("render_data")),
                                frames=reply.get("frames"), sha256=hashlib.sha256(data).hexdigest())
    return result


def run(mode, directory):
    from tools.init_config import create
    from tools.setup_hybrid import configure
    path = directory / "test.json"
    visual = mode != "rules-only"
    if visual:
        configure(path, directory / "trust", silent_video=True, visual_mode=mode)
    else:
        create(path, mode)
    cfg = json.loads(path.read_text())
    extra = directory / "markers.txt"
    extra.write_text("\n".join(group[0] for group in TEXT.values()) + "\n", encoding="utf8")
    cfg.update(blocklist_extra=str(extra), blocklist=str(ROOT / "blocklist.example.txt"))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        cfg["port"] = sock.getsockname()[1]
    path.write_text(json.dumps(cfg))
    proc = subprocess.Popen([sys.executable, "-B", "server.py", str(path)], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(150):
            if proc.poll() is not None:
                raise RuntimeError("server exited")
            try:
                health = request(cfg, "/health")
                break
            except ConnectionRefusedError:
                time.sleep(.1)
        else:
            raise TimeoutError("startup")
        if health["profile"] != cfg["protection_profile"] or health["detector"] is not visual:
            raise RuntimeError("unexpected profile or detector")
        result = measure(cfg, directory, visual)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(mode=mode, results=result, child_cpu_s=round(usage.ru_utime + usage.ru_stime, 4),
                child_peak_kib=usage.ru_maxrss)


if __name__ == "__main__":
    interfaces = {line.split(":")[0].strip() for line in Path("/proc/net/dev").read_text().splitlines()[2:]}
    if len(sys.argv) != 2 or sys.argv[1] not in MODES or interfaces != {"lo"}:
        sys.exit("Select rules-only, 320n-s2 or dual inside a loopback-only namespace.")
    os.environ["ORT_DISABLE_TELEMETRY"] = "1"
    sys.path.insert(0, str(ROOT))
    with tempfile.TemporaryDirectory() as folder:
        print(json.dumps(run(sys.argv[1], Path(folder)), indent=2))
