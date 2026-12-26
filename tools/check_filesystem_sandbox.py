"""Target Linux acceptance for Rev J. Uses only synthetic media/secret sentinels.

Run only with administrator-reviewed runtime root and supported Bubblewrap.
Never install packages, alter host sandbox settings, or change production config.
Exit nonzero on any unmet assertion. This is not a proof against kernel exploits.
"""
import argparse
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from filesystem_sandbox import build_plan, trusted_bwrap, trusted_runtime, LAUNCH_ENV
from tools.setup_hybrid import configure

PROBE = r"""
import os, subprocess, sys, tempfile
sys.path[:0] = SITE_DIRS
from native_egress import install
from filesystem_sandbox import assert_inner
install()
assert_inner()
sentinel = SENTINEL
# No host data is read or printed. Any unexpected access is a test failure.
def deny(call):
    try: result = call()
    except OSError: return
    if isinstance(result,int): os.close(result)
    raise AssertionError('unexpected filesystem access')
deny(lambda: os.open(sentinel,os.O_RDONLY))
deny(lambda: os.stat(sentinel))
deny(lambda: os.open(sentinel,os.O_WRONLY))
deny(lambda: os.open('/inputs/blocklist',os.O_WRONLY))
deny(lambda: os.open('/app/guardian.py',os.O_WRONLY))
for name in ('/app','/inputs','/etc'):
    file = name + '/guardian-namespace-probe-' + NONCE
    try: fd = os.open(file,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    except OSError: continue
    os.close(fd); os.unlink(file)
    raise AssertionError('unexpected writable directory')
with tempfile.TemporaryDirectory() as d:
    assert d.startswith('/tmp/')
    file=d+'/probe';open(file,'wb').write(b'private scratch')
    assert open(file,'rb').read()==b'private scratch'
# Subprocess inherits the mount and kernel socket restrictions.
program = "import os,sys,socket\ntry: os.stat(sys.argv[1])\nexcept OSError: pass\nelse: sys.exit(1)\ntry: socket.socket()\nexcept OSError: sys.exit(0)\nsys.exit(2)"
subprocess.run(['/usr/bin/python3','-I','-S','-c',program,sentinel],
               check=True,timeout=5)
print('FILESYSTEM_PROBE_PASS')
"""

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rootfs',required=True)
    parser.add_argument('--site-dir',action='append',default=[])
    args=parser.parse_args()
    # These checks deliberately precede any fixture creation or media access.
    try: trusted_bwrap(); trusted_runtime(args.rootfs)
    except (OSError,RuntimeError,ValueError,TypeError):
        print(json.dumps({"status":"NOT_RUN","reason":"reviewed rootfs or Bubblewrap unavailable"}))
        return 2
    from PIL import Image
    import base64, http.client, secrets, socket, time, wave
    from secure_ipc import Channel
    with tempfile.TemporaryDirectory(prefix="guardian-fs-acceptance-") as folder:
        d=Path(folder)
        config=configure(d/"config.json",d/"trust",silent_video=True)
        cfg=json.loads(config.read_text())
        # Only a synthetic fixture rule, never a real policy file, is opened for
        # the negative write test. Preserve exact content by copying the fixture.
        rule=d/"fixture-rules.txt"
        rule.write_bytes(Path(cfg["blocklist"]).read_bytes())
        cfg.update(blocklist=str(rule),media_process_enabled=True,media_process_warm=True,
                   media_filesystem_required=True,media_filesystem_runtime_root=args.rootfs,
                   media_filesystem_site_dirs=args.site_dir)
        sentinel=d/"private-sentinel.txt";sentinel.write_bytes(b"synthetic private canary")
        command,_=build_plan(cfg,"warm_media.py")
        command[-1] = ("SITE_DIRS="+repr(["/app",*args.site_dir])+";SENTINEL="+repr(str(sentinel))+
                       ";NONCE="+repr(secrets.token_hex(16))+"\n"+PROBE)
        result=subprocess.run(command,env=LAUNCH_ENV,stdin=subprocess.DEVNULL,
                              capture_output=True,text=True,timeout=35,close_fds=True)
        if result.returncode or result.stdout.strip()!="FILESYSTEM_PROBE_PASS":
            print(json.dumps({"status":"FAIL","stage":"namespace probe","exit_code":result.returncode}))
            return 2
        assert sentinel.read_bytes()==b"synthetic private canary"
        buf=io.BytesIO();im=Image.new("RGB",(64,64),"blue");im.save(buf,format="PNG")
        cases=[("image","/check/image",buf.getvalue())]
        buf=io.BytesIO();im.save(buf,format="GIF",save_all=True,
            append_images=[Image.new("RGB",(64,64),"green")],duration=100,loop=0)
        cases.append(("gif","/check/image",buf.getvalue()))
        video=d/"video.mp4"
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=blue:s=64x64:r=5:d=0.6",
                        "-c:v","libx264","-threads","1",str(video)],check=True,timeout=10)
        cases.append(("video","/check/video",video.read_bytes()))
        buf=io.BytesIO()
        with wave.open(buf,"wb") as wav:
            wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(16000)
            wav.writeframes(bytes(32000))
        cases.append(("silent-audio","/check/audio",buf.getvalue()))
        rows=[]
        # Exercise the actual encrypted server with the existing kernel socket
        # filter installed *before* Guardian initialization; no weaker test mode.
        for warm in (False, True):
            s=socket.socket();s.bind(("127.0.0.1",0));port=s.getsockname()[1];s.close()
            cfg.update(port=port,media_process_warm=warm)
            config.write_text(json.dumps(cfg))
            os.environ["ORT_DISABLE_TELEMETRY"] = "1"
            process=subprocess.Popen([sys.executable,"-u",str(ROOT/"server.py"),str(config)],
                cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                start_new_session=True,close_fds=True)
            def request(route,data):
                c=http.client.HTTPConnection("127.0.0.1",port,timeout=35)
                try:
                    c.request("GET","/health");r=c.getresponse()
                    hello=json.loads(r.read())
                    if route is None:return hello
                    ch=Channel(cfg["token"],hello["ipc_session"])
                    wire=ch.pack(route,data)
                    c.request("POST","/ipc/v2",wire,{"Content-Type":"application/octet-stream"})
                    r=c.getresponse()
                    if r.status!=200:raise RuntimeError("IPC status")
                    return json.loads(ch.open(wire[:12],r.read()))
                finally:c.close()
            try:
                deadline=time.monotonic()+20
                while time.monotonic()<deadline:
                    if process.poll() is not None:raise RuntimeError("server startup")
                    try:request(None,b"");break
                    except OSError:time.sleep(.1)
                else:raise RuntimeError("server deadline")
                for name,route,data in cases:
                    t=time.monotonic();out=request(route,data)
                    rows.append({"warm":warm,"case":name,"decision":out.get("decision"),
                                 "ms":round((time.monotonic()-t)*1000,2)})
                    if out.get("decision")!="allow" or not out.get("render_data"):
                        print(json.dumps({"status":"FAIL","stage":"encrypted media path","cases":rows}))
                        return 2
                out=request("/check/image",b"not a valid image")
                if out.get("decision")=="allow":raise RuntimeError("invalid media approved")
            finally:
                import signal
                if process.poll() is None:
                    os.killpg(process.pid,signal.SIGTERM)
                    try:process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid,signal.SIGKILL);process.wait(timeout=5)
        assert sentinel.read_bytes()==b"synthetic private canary"
        print(json.dumps({"status":"PASS","namespace_probe":True,
                          "synthetic_cases":rows,"scope":"reviewed target Linux only"}))
    return 0
if __name__=="__main__":
    try: sys.exit(main())
    except Exception as exc:
        print(json.dumps({"status":"FAIL","error_type":type(exc).__name__}))
        sys.exit(2)
