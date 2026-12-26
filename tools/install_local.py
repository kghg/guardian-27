"""Offline install from administrator-approved platform wheel lock; never installs from a live index."""
import argparse,hashlib,json,os,subprocess,sys,tempfile,venv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
from wheel_lock import checked_lock
from importlib.util import spec_from_file_location, module_from_spec
_spec=spec_from_file_location('guardian_wheel_security',ROOT/'maintenance/wheel_security.py')
_security=module_from_spec(_spec);_spec.loader.exec_module(_security)

def run(cmd):subprocess.run(list(map(str,cmd)),cwd=ROOT,check=True)
def main():
 os.environ["ORT_DISABLE_TELEMETRY"] = "1"
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mode',choices=['rules','hybrid'],default='rules');p.add_argument('--home',type=Path,default=Path.home()/'.guardian');p.add_argument('--wheel-dir',type=Path,default=ROOT/'wheelhouse');p.add_argument('--approved-lock',type=Path);p.add_argument('--reviewed-license',action='store_true');p.add_argument('--silent-video',action='store_true');p.add_argument('--start',action='store_true');p.add_argument('--extension-id');a=p.parse_args()
 if not a.approved_lock:p.error('An independently reviewed complete hash lock is required. See START_HERE.md. No network installation.')
 lock=checked_lock(a.approved_lock)
 _security.reject_known_affected(lock,a.wheel_dir)
 if not any(line.startswith('cryptography==51.0.1 --hash=sha256:') for line in lock.splitlines()):p.error('V24 requires reviewed cryptography 51.0.1 hash pin; use a new approved lock for your platform.')
 home=a.home.resolve();home.mkdir(mode=0o700,parents=True,exist_ok=True)
 if os.name=='posix' and (home.stat().st_uid!=os.getuid() or home.stat().st_mode&0o077):p.error('installation directory must be private (0700)')
 if a.mode=='hybrid' and not a.reviewed_license:p.error('Review HYBRID_SETUP.md and model/package licenses, then pass --reviewed-license.')
 config=home/('hybrid.json' if a.mode=='hybrid' else 'rules.json');env=home/('visual-venv' if a.mode=='hybrid' else 'rules-venv')
 if not env.exists():venv.EnvBuilder(with_pip=True).create(env)
 py=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
 if a.mode=='hybrid':
  n=json.loads((ROOT/'manifests/nudenet-wheel.json').read_text());f=ROOT/'wheelhouse'/n['wheel']
  with f.open('rb') as fp:
   if hashlib.file_digest(fp,'sha256').hexdigest()!=n['sha256']:raise ValueError('bundled NudeNet mismatch')
 with tempfile.TemporaryDirectory() as d:
  req=Path(d)/'approved.txt';req.write_text(lock)
  run([py,'-m','pip','--isolated','--disable-pip-version-check','install','--no-index','--no-deps','--require-hashes','--only-binary=:all:','--force-reinstall','--find-links',a.wheel_dir.resolve(),'-r',req]);run([py,'-m','pip','check'])
 run([py,'-c','from cryptography.hazmat.primitives.ciphers.aead import AESGCM'])
 if a.mode=='hybrid':
  if not config.exists():run([py,ROOT/'tools/setup_hybrid.py','--config',config,'--trust-dir',home/'visual-trust','--reviewed-license']+(['--silent-video'] if a.silent_video else []))
  run([py,ROOT/'tools/check_hybrid.py','--config',config]);entry=ROOT/'server.py'
 else:
  if not config.exists():run([py,ROOT/'tools/init_config.py','--output',config])
  entry=ROOT/'run_rules.py'
 if a.extension_id:run([py,ROOT/'tools/enroll_origin.py',config,a.extension_id])
 print('Private config path:',config);print('Extension directory:',ROOT/'extension');print('Use Chrome extension ID enrollment, then configure secret locally. Never share config.');print('Start with:',str(py),str(entry),str(config),flush=True)
 if a.start:
  if not a.extension_id:raise ValueError('enroll extension ID first')
  run([py,entry,config])
if __name__=='__main__':main()
