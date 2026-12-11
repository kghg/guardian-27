"""Local readiness load. Model authorization may update monotonic trust state. No downloads, config creation, or key export."""
import argparse,importlib.util,json,platform,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from guardian import Guardian,DEFAULT_CONFIG
from profiles import describe

def inspect(config):
    cfg=dict(DEFAULT_CONFIG);cfg.update(json.loads(Path(config).read_text(encoding='utf-8')))
    if not isinstance(cfg.get('token'),str) or not cfg['token']:raise ValueError('existing configured token required')
    g=Guardian(cfg);caps=describe(g);caps.pop('policy_id')
    checks={role:('LOADED' if caps[field] else 'MISSING_OR_NOT_CONFIGURED') for role,field in [('visual','visual'),('semantic','semantic'),('speech','speech'),('acoustic','acoustic')]}
    checks['ffmpeg']='FOUND' if shutil.which('ffmpeg') and shutil.which('ffprobe') else 'MISSING'
    checks['tesseract']='FOUND' if shutil.which('tesseract') else 'MISSING'
    return {'profile':caps,'checks':checks,'environment':{'platform':platform.system(),'machine':platform.machine(),'python':platform.python_version()},'production_readiness':'NOT VERIFIED','accuracy':'NOT RUN','physical_device_performance':'NOT RUN'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',required=True);a=p.parse_args();print(json.dumps(inspect(a.config),ensure_ascii=False,indent=2))
