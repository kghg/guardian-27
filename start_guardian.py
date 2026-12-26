"""Interactive, explicit desktop launcher. No auto-start, no device policy changes."""
import json, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
HOME=Path.home()/'.guardian'

def main():
 print('Guardian 20 — تشغيل محلي / Local desktop launcher')
 print('1 — قواعد فقط / Rules only\n2 — قواعد + NudeNet / Hybrid\n0 — خروج / Exit')
 choice=input('> ').strip()
 if choice not in ('1','2'):return 0
 mode='hybrid' if choice=='2' else 'rules';config=HOME/(mode+'.json')
 if not config.is_file():
  print('Initial setup requires an approved offline wheel lock. See START_HERE.md.')
  return 2
 cfg=json.loads(config.read_text(encoding='utf-8'))
 if cfg.get('protection_profile')!=('local-ai' if mode=='hybrid' else 'rules-only'):raise ValueError('profile mismatch; review configuration')
 py=HOME/('visual-venv' if mode=='hybrid' else 'rules-venv')/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
 if not py.is_file():raise FileNotFoundError('Runtime missing; repair setup using START_HERE.md')
 print('Extension directory:',ROOT/'extension');print('Local configuration (keep private):',config)
 os.environ["ORT_DISABLE_TELEMETRY"] = "1"
 return subprocess.call([str(py),str(ROOT/('server.py' if mode=='hybrid' else 'run_rules.py')),str(config)],cwd=ROOT)
if __name__=='__main__':
 try:raise SystemExit(main())
 except (OSError,ValueError,KeyboardInterrupt,EOFError) as e:print('Setup/start stopped:',type(e).__name__);raise SystemExit(1)
