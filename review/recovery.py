"""Synthetic offline rules setup and failure rehearsal. No installed state."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.init_config import create
from tools.trial_ipc import exchange
from guardian import load_config

def check(ok):
    if not ok:
        raise RuntimeError('unexpected recovery result')

def attempt(path, cfg, old=None):
    with subprocess.Popen([sys.executable,'-B','run_rules.py',str(path)],cwd=ROOT,
                          stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
        try:
            for _ in range(150):
                check(proc.poll() is None)
                try:
                    exchange(cfg['port'],cfg['token'])
                    break
                except ConnectionRefusedError:
                    time.sleep(.1)
            else:
                raise TimeoutError('service')
            if old:
                try:
                    exchange(cfg['port'],old)
                except ValueError as exc:
                    check(str(exc)=='encrypted request')
                else:
                    raise RuntimeError('retired token accepted')
                exchange(cfg['port'],cfg['token'])
        finally:
            proc.terminate()

def provision(path):
    create(path,'rules-only')
    cfg=load_config(path)
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        cfg['port']=s.getsockname()[1]
    path.write_text(json.dumps(cfg))
    check(path.stat().st_mode & 0o077 == 0)
    return cfg

def main(folder):
    path=folder/'local.json'
    cfg=provision(path)
    attempt(path,cfg)
    trusted=path.read_bytes()
    try:
        create(path,'rules-only')
    except FileExistsError:
        pass
    else:
        raise RuntimeError('overwrite')
    check(path.read_bytes()==trusted)
    partial=folder/'update.part'
    partial.write_bytes(trusted[:8])
    check(path.read_bytes()==trusted)
    try:
        load_config(partial)
    except ValueError:
        pass
    else:
        raise RuntimeError('accepted truncated config')
    attempt(path,cfg)
    path.unlink()
    replacement=provision(path)
    check(cfg['token']!=replacement['token'])
    attempt(path,replacement,cfg['token'])
    print('PASS fresh rules, collision, interrupted staging, restart, token rotation and rejection')
if __name__=='__main__':
    os.umask(0o077)
    with tempfile.TemporaryDirectory() as directory:
        main(Path(directory))
