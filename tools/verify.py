"""Tool-neutral verification entry point. Never treats skipped/unavailable tests as passed."""
import argparse,json,platform,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--browser',action='store_true');p.add_argument('--output',default='reports/verification-latest.json');a=p.parse_args();jobs=[('historical-rules',[sys.executable,'tests/test_filter.py']),('http',[sys.executable,'tests/test_server.py']),('v3',[sys.executable,'tests/test_v3.py']),('v4',[sys.executable,'tests/test_v4.py']),('v5',[sys.executable,'tests/test_v5.py']),('adapter-contracts',['node','tests/test_adapters.js']),('v6-privacy',[sys.executable,'tests/test_v6.py']),('privacy-broker',['node','tests/test_privacy_broker.js']),('v7',[sys.executable,'tests/test_v7.py']),('portable-policy',['node','tests/test_policy.js']),('v8-rules',[sys.executable,'tests/test_v8.py']),('search-routes',['node','tests/test_search_routes.js']),('search-broker',['node','tests/test_search_broker.js']),('locked-search',['node','tests/test_locked_search.js']),('locked-dnr',[sys.executable,'tests/test_locked_dnr.py']),('v10-hybrid',[sys.executable,'tests/test_v10.py']),('v12-long-video',[sys.executable,'tests/test_v12.py']),('v12-local-player',['node','tests/test_local_player.js']),('admin-guard',['node','tests/test_admin_guard.js']),('admin-broker',['node','tests/test_admin_broker.js']),('locked-integrity',[sys.executable,'tools/check_locked_policy.py']),('v13-security',[sys.executable,'tests/test_v13_security.py'])]
    jobs += [('syntax:'+f.name,['node','--check',str(f)]) for f in sorted((ROOT/'extension').glob('*.js'))]
    if a.browser:jobs.extend([('offline-browser',[sys.executable,'tests/browser_offline.py']),('rules-browser',[sys.executable,'tests/browser_rules.py']),('locked-search-browser',[sys.executable,'tests/browser_locked_search.py']),('v12-css-browser',[sys.executable,'tests/browser_v12.py'])])
    rows=[]
    for name,cmd in jobs:
        start=time.monotonic()
        try:
            r=subprocess.run(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=120);status='PASS' if r.returncode==0 and 'skipped=' not in r.stdout else 'PARTIAL' if r.returncode==0 else 'FAIL';detail=r.stdout[-16000:]
        except (FileNotFoundError,subprocess.TimeoutExpired) as exc:status='NOT RUN' if isinstance(exc,FileNotFoundError) else 'FAIL';detail=type(exc).__name__
        rows.append(dict(id=name,status=status,seconds=round(time.monotonic()-start,3),command=cmd,output=detail));print(name,status,flush=True)
    if not a.browser:rows.append(dict(id='offline-browser',status='NOT RUN',reason='--browser not requested'))
    for name in ('real-model-accuracy','installed-extension-live-platforms','real-device-energy','joint-performance-UX'):rows.append(dict(id=name,status='NOT RUN',reason='Separate physical/live/model acceptance requires appropriate environment and independent data.'))
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(dict(environment=dict(python=sys.version,platform=platform.platform()),checks=rows),indent=2),encoding='utf-8')
    return int(any(r['status']=='FAIL' for r in rows))
if __name__=='__main__':raise SystemExit(main())
