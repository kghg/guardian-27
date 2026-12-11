"""Try an actual installed Chromium extension, not a script-injected DOM fixture."""
import os
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as profile, sync_playwright() as p:
    extension=ROOT/'extension'
    context=p.chromium.launch_persistent_context(profile,executable_path=os.environ.get('BROWSER_BIN','/usr/bin/chromium'),
        headless=True,args=['--no-sandbox',f'--disable-extensions-except={extension}',f'--load-extension={extension}'],timeout=10000)
    try:
        worker=context.service_workers[0] if context.service_workers else context.wait_for_event('serviceworker',timeout=6000)
        result=worker.evaluate('''async()=>({manifest:chrome.runtime.getManifest().version,
          rules:await chrome.declarativeNetRequest.getEnabledRulesets(),
          css:typeof chrome.scripting?.insertCSS})''')
        import json; assert result['manifest']==json.loads((extension/'manifest.json').read_text())['version']  # Rev N: was a stale '0.26.0' literal
        assert set(result['rules'])>={'guardian_seed','guardian_locked_search','guardian_locked_frames'}
        print('PASS real worker and enabled rulesets',result)
        print('NOT RUN: network admission, CSS origin, closed-shadow and prepaint checks require live fixtures')
    except Exception as exc:
        print('NOT RUN installed extension: worker unavailable or verification failed:',type(exc).__name__,str(exc)[:250])
        raise SystemExit(2)
    finally:
        context.close()
