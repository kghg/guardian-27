"""Opt-in one-shot media worker; Linux process/egress/resource boundary.
NOT a complete filesystem sandbox. No automatic fallback. No browser data logs.
The trusted local Python environment and config are part of the trust boundary.
"""
import json, os, signal, struct, subprocess, sys, time
from pathlib import Path
from threading import Lock
from worker_policy import WorkerPolicy

MAX_INPUT = 32 * 1024**2
MAX_CONFIG = 65536
MAX_OUTPUT = 48 * 1024**2
OPERATIONS = {"image": "check_image_bytes", "video": "check_browser_video", "audio": "check_browser_audio"}
ROOT = Path(__file__).resolve().parent
def unknown(reason):
    return {"decision":"unknown", "reasons":[reason]}

class MediaProcess:
    def __init__(self, cfg, *, timeout=30):
        if type(cfg.get("media_filesystem_required",False)) is not bool:
            raise ValueError("invalid filesystem flag")
        self.cfg = dict(cfg, media_process_enabled=False, media_process_warm=False)
        for key in ("token","allowed_origins"):
            self.cfg.pop(key,None)
        self.timeout = timeout
        self.lock = Lock()
        try:self.policy_inputs=WorkerPolicy(self.cfg)
        except (OSError,TypeError,ValueError):self.policy_inputs=None
    def run(self, operation, data):
        if sys.platform != "linux" or operation not in OPERATIONS or type(data) is not bytes or not 0 < len(data) <= MAX_INPUT:
            return unknown("media-process-input")
        if not self.lock.acquire(False):
            return unknown("media-process-busy")
        try:
            deadline = time.monotonic() + self.timeout
            if self.policy_inputs is None or not self.policy_inputs.current():return unknown("media-process-policy-changed")
            launch = None
            child_cfg = self.cfg
            if self.cfg.get("media_filesystem_required") is True:
                from filesystem_sandbox import build_plan, LAUNCH_ENV
                try: launch, child_cfg = build_plan(self.cfg, "media_process.py")
                except (OSError, RuntimeError, ValueError, TypeError):
                    return unknown("media-filesystem-unavailable")
            config = json.dumps({"operation":operation,"config":child_cfg},allow_nan=False).encode()
            if len(config)>MAX_CONFIG:
                return unknown("media-process-config")
            # Anonymous RAM-backed file descriptors; fail closed if memfd is unavailable.
            # No named raw request file or unbounded pipe buffering.
            import fcntl
            with os.fdopen(os.memfd_create("guardian-input",os.MFD_CLOEXEC|os.MFD_ALLOW_SEALING),"w+b") as src, \
                 os.fdopen(os.memfd_create("guardian-output",os.MFD_CLOEXEC),"w+b") as dst:
                src.write(struct.pack("!I",len(config)));src.write(config);src.write(data);src.flush()
                fcntl.fcntl(src.fileno(),fcntl.F_ADD_SEALS,fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL)
                src.seek(0)
                env={k:os.environ[k] for k in ("PATH","LANG","LC_ALL","PYTHONPATH","GUARDIAN_DECODER_SANDBOX") if k in os.environ}
                env.update(ORT_DISABLE_TELEMETRY="1",PYTHONNOUSERSITE="1",PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
                if launch is not None:
                    env = dict(LAUNCH_ENV)
                else:
                    launch = [sys.executable,"-s",str(ROOT/"media_process.py"),"--worker"]
                if time.monotonic() >= deadline:
                    return unknown("media-process-deadline")
                proc=subprocess.Popen(launch,
                    stdin=src,stdout=dst,stderr=subprocess.DEVNULL,env=env,start_new_session=True,close_fds=True)
                try:
                    proc.wait(timeout=max(0, deadline-time.monotonic()))
                except subprocess.TimeoutExpired:
                    try:os.killpg(proc.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    proc.wait()
                    return unknown("media-process-deadline")
                finally:
                    # Reap any descendants remaining in this process group.
                    try:os.killpg(proc.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                if proc.returncode or not 0 < dst.tell() <= MAX_OUTPUT:
                    return unknown("media-process-failed")
                dst.seek(0)
                from strict_json import loads
                result=loads(dst.read(MAX_OUTPUT+1))
                if not isinstance(result,dict) or result.get("decision") not in ("allow","block","review","unknown"):
                    return unknown("media-process-result")
                if result["decision"]=="allow":
                    prefixes={"image":("data:image/png;base64,",),"video":("data:video/webm;base64,",),"audio":("data:audio/wav;base64,",)}
                    # Only canonical output from the existing scanner may be rendered.
                    if not isinstance(result.get("render_data"),str) or not result["render_data"].startswith(prefixes[operation]):
                        return unknown("media-process-canonical")
                if not self.policy_inputs.current():return unknown("media-process-policy-changed")
                return result
        except Exception:
            return unknown("media-process-error")
        finally:
            self.lock.release()

def main():
    import resource
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_FSIZE,(MAX_OUTPUT,MAX_OUTPUT))
    resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
    resource.setrlimit(resource.RLIMIT_CPU,(25,26))
    resource.setrlimit(resource.RLIMIT_NOFILE,(128,128))
    os.umask(0o077)
    from native_egress import install
    install()
    from strict_json import loads
    source=sys.stdin.buffer
    header=source.read(4)
    if len(header)!=4:return 2
    size=struct.unpack("!I",header)[0]
    if not 0<size<=MAX_CONFIG:return 2
    raw=source.read(size)
    if len(raw)!=size:return 2
    request=loads(raw)
    if not isinstance(request,dict) or request.get("operation") not in OPERATIONS or not isinstance(request.get("config"),dict):return 2
    cfg=request["config"]
    if cfg.get("media_process_enabled") is not False or cfg.get("media_filesystem_required",False) is not False:return 2
    if cfg.get("media_filesystem_inner") is True:
        from filesystem_sandbox import assert_inner
        assert_inner()
    data=source.read(MAX_INPUT+1)
    if not 0<len(data)<=MAX_INPUT:return 2
    # Suppress engine diagnostic output on the protocol channel.
    from contextlib import redirect_stdout
    with redirect_stdout(sys.stderr):
        from guardian import Guardian
        result=getattr(Guardian(cfg),OPERATIONS[request["operation"]])(data)
    encoded=json.dumps(result,allow_nan=False,separators=(",",":")).encode()
    if not 0<len(encoded)<=MAX_OUTPUT:return 2
    sys.stdout.buffer.write(encoded)
    return 0

if __name__=="__main__":
    if sys.argv[1:]!=["--worker"]:sys.exit(2)
    sys.exit(main())
