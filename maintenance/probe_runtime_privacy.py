"""Manual Linux acceptance with synthetic inputs. No capture of socket arguments."""
import errno
import io
import json
import os
from pathlib import Path
import socket
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def check_namespace():
    # A precondition only. The caller must provide the isolated network namespace.
    interfaces = [row.partition(":")[0].strip()
                  for row in Path("/proc/net/dev").read_text().splitlines()[2:]]
    require(interfaces == ["lo"], "run in a disposable loopback-only namespace")
    require(os.environ.get("ORT_DISABLE_TELEMETRY") == "0", "start with the test override")
    require(not {"onnxruntime", "nudenet"}.intersection(sys.modules), "fresh process required")


def check_native():
    from native_egress import install
    for kind in (socket.SOCK_STREAM, socket.SOCK_DGRAM):
        with socket.socket(socket.AF_INET, kind):
            pass
    install()
    for kind in (socket.SOCK_STREAM, socket.SOCK_DGRAM):
        try:
            with socket.socket(socket.AF_INET, kind):
                raise RuntimeError("socket creation still permitted")
        except OSError as exc:
            require(exc.errno == errno.EPERM, "unexpected socket error")


def check_rules():
    from guardian import DEFAULT_CONFIG, Guardian
    engine = Guardian(dict(DEFAULT_CONFIG, protection_profile="rules-only",
                           blocklist=str(ROOT / "blocklist.example.txt")))
    engine.check_text("synthetic example")
    engine.check_url("https://example.invalid/")
    require(not engine.has_detector and not engine.media_process, "unexpected detector")
    require(not {"onnxruntime", "nudenet"}.intersection(sys.modules), "unexpected model import")


def check_silero():
    from audio_signals import SileroDiagnostic
    detector = SileroDiagnostic(ROOT / "models/audio-candidate/silero_vad.onnx")
    scores = detector.scores(bytes(2048))
    require(len(scores) == 2 and all(0 <= x <= 1 for x in scores), "unexpected VAD output")


def check_visual():
    import numpy as np
    from media_scan import NudeNetDetector
    from visual_stage2 import ExplicitClassifier, load_stage2

    image = np.zeros((64, 64, 3), dtype=np.uint8)
    for size, name in ((320, "320n.onnx"), (640, "640m.onnx")):
        detector = NudeNetDetector(ROOT / "models/visual-dual" / name, size)
        score, _ = detector.score_array(image)
        require(0 <= score <= 1, "unexpected visual score")
    model = ExplicitClassifier(load_stage2(ROOT / "models/visual-s2/nano-s2.onnx"))
    score, _ = model.score_array(image)
    require(0 <= score <= 1, "unexpected stage two score")


def check_workers():
    from PIL import Image
    from tools.setup_hybrid import configure
    from media_process import MediaProcess
    from warm_media import WarmMediaProcess

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        path = configure(root / "cfg.json", root / "trust", silent_video=True, visual_mode="320n-s2")
        cfg = json.loads(path.read_text())
        buf = io.BytesIO()
        Image.new("RGB", (64, 64), "blue").save(buf, format="PNG")
        png = buf.getvalue()
        for cls in (MediaProcess, WarmMediaProcess):
            worker = cls(cfg)
            require("token" not in worker.cfg and "allowed_origins" not in worker.cfg,
                    "unexpected worker credentials")
            try:
                result = worker.run("image", png)
                require(result.get("decision") == "allow", cls.__name__ + " failed")
                if cls is WarmMediaProcess:
                    process = worker.proc
                    second = worker.run("image", png)
                    require(second.get("decision") == "allow" and process is not None
                            and worker.proc is process and process.poll() is None, "warm reuse failed")
            finally:
                if cls is WarmMediaProcess:
                    worker.close()


def main(case):
    check_namespace()
    counts = {"name_resolution": 0, "connect": 0, "datagram": 0}

    def audit(event, args):
        if event.startswith("socket.get"):
            counts["name_resolution"] += 1
        elif event == "socket.connect":
            counts["connect"] += 1
        elif event in {"socket.sendto", "socket.sendmsg"}:
            counts["datagram"] += 1
        elif event == "import" and args[0].split(".")[0] in {"onnxruntime", "nudenet"}:
            require(os.environ.get("ORT_DISABLE_TELEMETRY") == "1", "unprotected import")

    sys.addaudithook(audit)
    cases = {"native": check_native, "rules": check_rules, "silero": check_silero,
             "visual": check_visual, "workers": check_workers}
    cases[case]()
    if case in ("visual", "silero"):
        require("onnxruntime" in sys.modules and os.environ["ORT_DISABLE_TELEMETRY"] == "1",
                "missing guarded ONNX runtime")
    print(case, "Python events in probe process", counts)
    require(not any(counts.values()), "review Python network events")


if __name__ == "__main__":
    main(sys.argv[1])
