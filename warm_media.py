"""Opt-in bounded persistent media worker (Linux). Not a filesystem sandbox.
No fallback to the parent, no queue, no network, bounded lifetime and protocol.
Configuration and policy files must remain immutable for the worker generation.
"""
import json
import os
import select
import signal
import struct
import subprocess
import sys
import time
from threading import Lock
from media_process import MAX_INPUT, MAX_CONFIG, MAX_OUTPUT, OPERATIONS, ROOT, unknown
from worker_policy import WorkerPolicy

MAX_REQUESTS = 16
MAX_LIFETIME = 90
IDLE_SECONDS = 30

def transfer(fd, count, deadline, data=None):
    """Read exactly count bytes or write all data before an absolute deadline."""
    if count < 0: raise ValueError("length")
    pos = 0
    target = bytearray(count) if data is None else memoryview(data)
    if len(target) != count: raise ValueError("length")
    while pos < count:
        left = deadline - time.monotonic()
        if left <= 0: raise TimeoutError()
        r, w, _ = select.select([fd] if data is None else [], [fd] if data is not None else [], [], left)
        if not (r or w): raise TimeoutError()
        try:
            if data is None:
                part = os.read(fd, min(65536, count-pos))
                if not part: raise EOFError()
                target[pos:pos+len(part)] = part
                pos += len(part)
            else:
                n = os.write(fd, target[pos:pos+65536])
                if not n: raise EOFError()
                pos += n
        except BlockingIOError:
            continue
    return target if data is None else None

class WarmMediaProcess:
    def __init__(self, cfg, *, timeout=30):
        if type(cfg.get("media_filesystem_required",False)) is not bool:
            raise ValueError("invalid filesystem flag")
        self.cfg = dict(cfg, media_process_enabled=False, media_process_warm=False)
        for k in ("token","allowed_origins"): self.cfg.pop(k,None)
        self._config = json.dumps(self.cfg,allow_nan=False,separators=(",",":")).encode()
        self.timeout = min(30,max(.01,float(timeout)))
        self.lock = Lock()
        self.proc = None
        self.started = 0
        self.count = 0
        self.poisoned = False
        try:self.policy_inputs=WorkerPolicy(self.cfg)
        except (OSError,TypeError,ValueError):self.policy_inputs=None

    def _stop(self):
        proc = self.proc
        if proc is None: return
        self.poisoned = True
        # Never use a broken generation again; reap descendants.
        try: os.killpg(proc.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        for pipe in (proc.stdin,proc.stdout):
            if pipe is not None: pipe.close()
        proc.wait(timeout=2)
        self.proc = None
        self.poisoned = False

    def close(self):
        with self.lock: self._stop()

    def _start(self,deadline):
        env={k:os.environ[k] for k in ("PATH","LANG","LC_ALL","PYTHONPATH","GUARDIAN_DECODER_SANDBOX") if k in os.environ}
        env.update(ORT_DISABLE_TELEMETRY="1",PYTHONNOUSERSITE="1",PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
        # Reuse trusted import paths of the already-running parent without
        # executing site/.pth startup hooks in the fresh worker.
        env["PYTHONPATH"]=os.pathsep.join(dict.fromkeys([str(ROOT),*(os.path.abspath(x) for x in sys.path if x)]))
        config = self._config
        if self.cfg.get("media_filesystem_required") is True:
            from filesystem_sandbox import build_plan, LAUNCH_ENV
            launch, child_cfg = build_plan(self.cfg, "warm_media.py")
            config = json.dumps(child_cfg,allow_nan=False,separators=(",",":")).encode()
            env = dict(LAUNCH_ENV)
        else:
            launch = [sys.executable,"-S","-s",str(ROOT/"warm_media.py"),"--worker"]
        if not 0<len(config)<=MAX_CONFIG:raise ValueError("worker config bound")
        if time.monotonic()>=deadline:raise TimeoutError()
        self.proc=subprocess.Popen(launch,
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env,
            start_new_session=True,close_fds=True,bufsize=0)
        self.started=time.monotonic();self.count=0
        for f in (self.proc.stdin,self.proc.stdout): os.set_blocking(f.fileno(),False)
        fd=self.proc.stdin.fileno()
        transfer(fd,4,deadline,struct.pack("!I",len(config)))
        transfer(fd,len(config),deadline,config)

    def run(self,operation,data):
        if sys.platform!="linux" or operation not in OPERATIONS or type(data) is not bytes or not 0<len(data)<=MAX_INPUT:
            return unknown("warm-media-input")
        if not 0<len(self._config)<=MAX_CONFIG:return unknown("warm-media-config")
        if not self.lock.acquire(False):return unknown("warm-media-busy")
        try:
            if self.policy_inputs is None or not self.policy_inputs.current():
                self._stop()
                return unknown("warm-media-policy-changed")
            deadline=time.monotonic()+self.timeout
            if self.proc is not None and (self.poisoned or self.proc.poll() is not None or self.count>=MAX_REQUESTS or time.monotonic()-self.started>=MAX_LIFETIME):
                self._stop()
            if self.proc is None:self._start(deadline)
            fd=self.proc.stdin.fileno(); out=self.proc.stdout.fileno()
            op=tuple(OPERATIONS).index(operation)
            transfer(fd,5,deadline,struct.pack("!BI",op,len(data)))
            transfer(fd,len(data),deadline,data)
            size=struct.unpack("!I",transfer(out,4,deadline))[0]
            if not 0<size<=MAX_OUTPUT:raise ValueError("output bound")
            from strict_json import loads
            result=loads(bytes(transfer(out,size,deadline)))
            if time.monotonic()>=deadline:raise TimeoutError()
            if not isinstance(result,dict) or result.get("decision") not in ("allow","block","review","unknown"):
                raise ValueError("result")
            if result["decision"]=="allow":
                prefix={"image":"data:image/png;base64,","video":"data:video/webm;base64,","audio":"data:audio/wav;base64,"}[operation]
                if not isinstance(result.get("render_data"),str) or not result["render_data"].startswith(prefix):
                    raise ValueError("canonical")
            if not self.policy_inputs.current():
                self._stop()
                return unknown("warm-media-policy-changed")
            self.count+=1
            return result
        except Exception:
            try:self._stop()
            except Exception:pass
            return unknown("warm-media-failed")
        finally:self.lock.release()

def main():
    import resource
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_FSIZE,(MAX_OUTPUT,MAX_OUTPUT))
    resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
    resource.setrlimit(resource.RLIMIT_CPU,(120,121))
    resource.setrlimit(resource.RLIMIT_NOFILE,(128,128))
    os.umask(0o077)
    # Separate protocol descriptor from Python and native diagnostic output.
    protocol=os.dup(1);os.dup2(2,1)
    os.set_blocking(0,False);os.set_blocking(protocol,False)
    from native_egress import install
    install()
    from strict_json import loads
    deadline=time.monotonic()+30
    size=struct.unpack("!I",transfer(0,4,deadline))[0]
    if not 0<size<=MAX_CONFIG:return 2
    cfg=loads(bytes(transfer(0,size,deadline)))
    if not isinstance(cfg,dict) or cfg.get("media_process_enabled") is not False or cfg.get("media_process_warm") is not False or cfg.get("media_filesystem_required",False) is not False:return 2
    if cfg.get("media_filesystem_inner") is True:
        from filesystem_sandbox import assert_inner
        assert_inner()
    from guardian import Guardian
    engine=Guardian(cfg)
    expires=time.monotonic()+MAX_LIFETIME
    for _ in range(MAX_REQUESTS):
        try:
            deadline=min(expires,time.monotonic()+IDLE_SECONDS)
            op,size=struct.unpack("!BI",transfer(0,5,deadline))
        except (EOFError,TimeoutError):return 0
        if op>=len(OPERATIONS) or not 0<size<=MAX_INPUT:return 2
        data=bytes(transfer(0,size,deadline))
        result=getattr(engine,OPERATIONS[tuple(OPERATIONS)[op]])(data)
        del data
        encoded=json.dumps(result,allow_nan=False,separators=(",",":")).encode()
        del result
        if not 0<len(encoded)<=MAX_OUTPUT:return 2
        deadline=min(expires,time.monotonic()+30)
        transfer(protocol,4,deadline,struct.pack("!I",len(encoded)))
        transfer(protocol,len(encoded),deadline,encoded)
        del encoded
    return 0

if __name__=="__main__":
    if sys.argv[1:]!=["--worker"]:sys.exit(2)
    try:sys.exit(main())
    except Exception:sys.exit(2)
