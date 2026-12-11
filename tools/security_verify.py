"""Append-only per-run evidence for synthetic regression tests. Never supply private browsing data."""
import argparse,datetime,hashlib,json,os,platform,re,secrets,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def timestamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def scrub(value):
    value=re.sub(r'(?im)(authorization\s*:\s*(?:bearer\s+)?|x-guardian-token\s*:\s*|(?:api[_-]?key|password|recovery|token)\s*[=:]\s*)[\'\"]?[A-Za-z0-9_+./=-]{12,}',r'\1[REDACTED]',value)
    return re.sub(r'-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----','[REDACTED PRIVATE KEY]',value,flags=re.S)
def suites(browser,actual):
    jobs=[(p.stem,[sys.executable,str(p.relative_to(ROOT))]) for p in sorted((ROOT/'tests').glob('test_*.py'))]
    jobs += [(p.stem,['node',str(p.relative_to(ROOT))]) for p in sorted((ROOT/'tests').glob('test_*.js'))]
    jobs += [('syntax:'+p.name,['node','--check',str(p.relative_to(ROOT))]) for p in sorted((ROOT/'extension').glob('*.js'))]
    jobs += [('locked-integrity',[sys.executable,'tools/check_locked_policy.py']),('wheel-integrity',[sys.executable,'tools/verify_runtime_wheels.py','wheelhouse']),('nudenet-wheel',[sys.executable,'tools/verify_wheel.py','wheelhouse/nudenet-3.4.2-py3-none-any.whl'])]
    if browser:jobs += [(p,[sys.executable,'tests/'+p+'.py']) for p in ('browser_offline','browser_rules','browser_locked_search','browser_v12','browser_v14','browser_search_v16')]
    if actual:jobs += [('actual-isolated-inference',[sys.executable,'tools/real_isolated_smoke.py'])]
    return jobs
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',action='store_true');p.add_argument('--actual-model',action='store_true');p.add_argument('--output-dir',type=Path,default=ROOT/'reports/security-runs');a=p.parse_args()
    a.output_dir.mkdir(mode=0o700,parents=True,exist_ok=True);run_id=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+secrets.token_hex(4)
    dest=a.output_dir/(run_id+'.jsonl');rows=[];fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as f:
        def emit(r):f.write(json.dumps(r,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
        emit({'type':'run_start','schema':1,'run_id':run_id,'utc':timestamp(),'environment':{'python':platform.python_version(),'os':platform.system(),'arch':platform.machine(),'release':platform.release()},'fixture_only':True,'source_integrity_sha256':hashlib.sha256((ROOT/'policy/integrity.json').read_bytes()).hexdigest()})
        for name,cmd in suites(a.browser,a.actual_model):
            start=time.monotonic();started=timestamp();emit({'type':'test_start','id':name,'utc':started,'command':[Path(cmd[0]).name,*cmd[1:]]});out=err='';rc=None
            try:
                r=subprocess.run(cmd,cwd=ROOT,capture_output=True,timeout=150);rc=r.returncode;out=r.stdout.decode('utf-8','replace');err=r.stderr.decode('utf-8','replace')
                status='FAIL' if rc else ('PARTIAL' if re.search(r'\bskipped[= ]+[1-9]\d*|\bNOT RUN\b|\bSKIP:',out+'\n'+err,re.I) else 'PASS')
            except FileNotFoundError:status='NOT RUN';err='required executable not installed'
            except subprocess.TimeoutExpired as e:status='FAIL';out=(e.stdout or b'').decode('utf-8','replace');err=(e.stderr or b'').decode('utf-8','replace')+'\nTIMEOUT'
            row={'type':'test_result','id':name,'started':started,'ended':timestamp(),'seconds':round(time.monotonic()-start,3),'status':status,'exit_code':rc,'stdout':scrub(out),'stderr':scrub(err)};rows.append(row);emit(row);print(name,status,flush=True)
        pending={'live-installed-extension':'requires approved real browser/device and live site testing','CVE-native-and-python':'requires current advisory database, platform lock and native SBOM','full-network-capture':'requires OS/browser packet capture with synthetic markers','independent-model-accuracy':'requires lawful independent reference dataset','physical-device-UX-energy':'requires device measurements','decoder-filesystem-sandbox':'requires independently verified isolated worker','native-platform-ports':'requires actual platform builds','signing-trust-chain':'requires independently distributed trusted key and managed release process'}
        if not a.browser:pending['browser-fixtures']='--browser not selected'
        if not a.actual_model:pending['actual-isolated-inference']='--actual-model not selected'
        for name,reason in pending.items():
            row={'type':'test_result','id':name,'status':'NOT RUN','reason':reason};rows.append(row);emit(row)
        counts={s:sum(r['status']==s for r in rows) for s in ('PASS','PARTIAL','FAIL','NOT RUN')};emit({'type':'run_end','utc':timestamp(),'counts':counts,'release_approved':False});print(counts,dest.name,flush=True)
    return 1 if counts['FAIL'] else 2 if counts['NOT RUN'] or counts['PARTIAL'] else 0
if __name__=='__main__':raise SystemExit(main())
