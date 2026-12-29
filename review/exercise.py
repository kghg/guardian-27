"""Exercise clean rules service setup from a fresh integrated tree in a disposable directory."""
# SPDX-License-Identifier: AGPL-3.0-only
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from integrate import ROOT, materialize
from test_integration import verify
from build import pinned
from rules_evidence import evidence

BASE = 'f1949e3de4f81fef81e42baebf69b599515e8e2e'

def prior(directory):
    """Read a fixed previous dev revision only inside a temporary, offline test."""
    directory.mkdir(mode=0o700)
    paths = subprocess.check_output(['git','ls-tree','--name-only',BASE],cwd=ROOT).decode().splitlines()
    names = [p for p in paths if p.endswith('.py')]
    names += ['tools/trial_ipc.py','tools/init_config.py','blocklist.example.txt',
              'blocklist_extra.txt','domains.seed.txt','allowlist.txt',
              'policy/domain_candidate/domains.txt','policy/domain_public/adult_public.txt',
              'policy/domain_public/bypass.txt','policy/domain_public/exceptions.txt']
    for name in names:
        path = directory/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(subprocess.check_output(['git','show',BASE+':'+name],cwd=ROOT))


def run(*args, cwd=ROOT):
    subprocess.run(args,check=True,timeout=150,cwd=cwd,stdin=subprocess.DEVNULL)

def install(base):
    lock = ROOT/'manifests/linux-cp313-x86_64.candidate.lock'
    pinned(lock,'549956ea0930e4b56455abe404faf523bd2c769b4d1ec6922cf9c65e902efeb7')
    run(sys.executable,'-I','-m','venv','--without-pip',base)
    py = base/'bin/python'
    pip = ['python3','-I','-m','pip','--isolated','--disable-pip-version-check','--no-cache-dir','--python',py]
    run(*pip,'install','--no-index','--only-binary=:all:','--require-hashes','--find-links=wheelhouse','-r',lock)
    run(*pip,'check')
    run(py,'-IB','-c',"""import importlib.util, importlib.metadata
names={p.name.lower() for p in importlib.metadata.distributions()}
if names!={'cryptography','cffi','pycparser'}:raise RuntimeError('unexpected dependencies')
for name in ('PIL','brotli','_brotli','torch','onnxruntime','cv2'):
    if importlib.util.find_spec(name) is not None:raise RuntimeError('unexpected import')
""")
    return py

def exercise(inputs):
    if os.geteuid()==0 or sys.version_info[:2]!=(3,13) or sys.platform!='linux':
        raise RuntimeError('Use non-root Linux CPython 3.13')
    if {s.split(':')[0].strip() for s in Path('/proc/net/dev').read_text().splitlines()[2:]}!={'lo'}:
        raise RuntimeError('loopback-only namespace required')
    with tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder)
        root=tmp/'app'
        materialize(inputs,root)
        verify(inputs,root)
        # Keep the test harness separate from the canonical tree.
        (root/'review').mkdir()
        for name in ('run_rules.py','tools/trial_ipc.py','review/recovery.py'):
            shutil.copyfile(ROOT/name,root/name)
        def check(py):
            run(py,'-IB','review/recovery.py',cwd=root)
        evidence()
        old=tmp/'baseline'
        prior(old)
        previous=install(tmp/'one')
        def baseline(tag):
            folder=tmp/tag
            folder.mkdir(mode=0o700)
            run(previous,'-IB','tools/trial_ipc.py',folder,cwd=old)
        baseline('start')

        check(previous)
        run(sys.executable,'-I','-m','venv','--without-pip',tmp/'partial')
        run(tmp/'partial/bin/python','-IB','-c',
            "import importlib.util,sys; sys.exit(importlib.util.find_spec('cryptography') is not None)")
        check(previous)
        baseline('interrupted')
        check(install(tmp/'two'))
        baseline('return')
        print('PASS previous dev service, clean integrated staging and return with independent state')
        check(previous)
        # Only our own disposable environments are removed.
        for name in ('one','two','partial'):
            shutil.rmtree(tmp/name)
        check(install(tmp/'one'))
        print('PASS disposable rules setup, interruption, temporary fallback and reinstall')

if __name__=='__main__':
    os.umask(0o077)
    exercise(sys.argv[1])
