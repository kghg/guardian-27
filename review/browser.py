"""Launch the checked out development extension with a fresh offline service."""
import hashlib
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.init_config import create
from tools.setup_hybrid import configure
from tools.measure_local import request

def trial(chrome, mode, folder):
    cfg = folder/'config.json'
    if mode == 'rules':
        create(cfg,'rules-only')
    else:
        configure(cfg,folder/'trust',silent_video=True,visual_mode='320n-s2')
    settings = json.loads(cfg.read_text())
    digest = hashlib.sha256(str(ROOT/'extension').encode()).hexdigest()[:32]
    ident = ''.join(chr(97+int(c,16)) for c in digest)
    marker = folder/'extra.txt'
    marker.write_text('violet marker\n')
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        settings.update(allowed_origins=['chrome-extension://'+ident],
                        port=s.getsockname()[1],blocklist_extra=str(marker))
    cfg.write_text(json.dumps(settings))
    with subprocess.Popen([sys.executable,'-B','server.py',str(cfg)],cwd=ROOT,
                          stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as server:
        try:
            for _ in range(300):
                if server.poll() is not None:
                    raise RuntimeError('server stopped')
                try:
                    health=request(settings,'/health')
                    if bool(health['detector']) != (mode=='hybrid'):
                        raise RuntimeError('unexpected detector')
                    break
                except ConnectionRefusedError:
                    time.sleep(.1)
            else:
                raise TimeoutError('service startup')
            subprocess.run(['node','review/browser.mjs',chrome,folder/'profile',cfg],
                           check=True,timeout=80,cwd=ROOT)
        finally:
            server.terminate()

if __name__ == '__main__':
    if {x.split(':')[0].strip() for x in Path('/proc/net/dev').read_text().splitlines()[2:]}!={'lo'}:
        raise SystemExit('Requires loopback only')
    for mode in ('rules','hybrid'):
        with tempfile.TemporaryDirectory() as tmp:
            trial(sys.argv[1],mode,Path(tmp))
