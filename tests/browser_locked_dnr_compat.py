"""Real Chromium DNR admission + matching for the Rev N compat layer (no network; testMatchOutcome).
Requires Playwright + a Chromium binary (CHROMIUM env or /usr/bin/chromium). Exits 0 on PASS.
Optional BENIGN=<file with one benign query per line> adds false-positive probes."""
import json, os, sys, tempfile, time, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[1]; EXT = R / 'extension'
terms = list(dict.fromkeys(r['term'] for r in json.loads((R / 'policy/source_records.json').read_text())))
routes = ['https://www.google.com/search?q=', 'https://www.google.com/search?hl=en&q=', 'https://www.bing.com/search?q=',
          'https://www.reddit.com/r/test/search/?q=', 'https://duckduckgo.com/?q=', 'https://html.duckduckgo.com/html/?q=',
          'https://search.yahoo.com/search?fr=x&p=', 'https://www.youtube.com/results?search_query=', 'https://x.com/search?q=', 'https://search.brave.com/search?q=']
enc = [lambda t: urllib.parse.quote_plus(t), lambda t: urllib.parse.quote(t, safe='')]
pos = sorted({r + e(t) + suf for r in routes for t in terms for e in enc for suf in ('', '&src=typed')})
pos += [r + urllib.parse.quote_plus(t.upper()) for r in routes[:2] for t in terms if t.isascii()]  # DNR case-folding is ASCII-only; non-ASCII case variants stay with locked_search.js
neg = ['https://www.youtube.com/shorts/HLHFiUS-UGM', 'https://example.invalid/search?q=adult', 'https://google.com.evil.invalid/search?q=adult',
       'https://www.google.com/search?q=weather+forecast', 'https://www.google.com/search?q=adulthood', 'https://www.google.com/search?q=sextant',
       'https://www.bing.com/search?q=essex+county', 'https://www.youtube.com/watch?v=abc', 'https://search.yahoo.com/search?p=python+tutorial']
if os.environ.get('BENIGN'):
    import subprocess
    qs = [b.strip() for b in Path(os.environ['BENIGN']).read_text().splitlines() if b.strip()]
    js_hits = json.loads(subprocess.run(['node', '-e', '''global.GuardianLockedData=require(process.argv[1]+"/locked_search_data.js");global.GuardianLockedFuzzyExceptions=require(process.argv[1]+"/locked_search_fuzzy_exceptions.js");
const L=require(process.argv[1]+"/locked_search.js");const q=JSON.parse(require("fs").readFileSync(0,"utf8"));console.log(JSON.stringify(q.map(x=>L.matches(x))))''', str(EXT)],
        input=json.dumps(qs), capture_output=True, text=True, check=True).stdout)
    # A false positive is a DNR match on a query that the authoritative JS policy does NOT redirect.
    neg += ['https://www.google.com/search?q=' + urllib.parse.quote_plus(b) for b, h in zip(qs, js_hits) if not h]
chrome = os.environ.get('CHROMIUM', '/usr/bin/chromium')
with tempfile.TemporaryDirectory() as prof, sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(prof, executable_path=chrome, headless=True, args=['--no-sandbox', f'--disable-extensions-except={EXT}', f'--load-extension={EXT}'])
    w = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event('serviceworker'); time.sleep(1.5)
    js = """async(a)=>{const [urls,ty]=a;const out=[];for(const u of urls){const t=await chrome.declarativeNetRequest.testMatchOutcome({url:u,type:ty});out.push(t.matchedRules.map(x=>x.rulesetId))}return out}"""
    enabled = w.evaluate('async()=>await chrome.declarativeNetRequest.getEnabledRulesets()')
    avail = w.evaluate('async()=>await chrome.declarativeNetRequest.getAvailableStaticRuleCount()')
    t0 = time.perf_counter(); P = w.evaluate(js, [pos, 'main_frame']); N = w.evaluate(js, [neg, 'main_frame']); F = w.evaluate(js, [pos[::7], 'sub_frame']); dt = time.perf_counter() - t0
    ctx.close()
miss = [u for u, m in zip(pos, P) if not m]; fp = [u for u, m in zip(neg, N) if m]; fmiss = [u for u, m in zip(pos[::7], F) if not m]
res = {'enabled': enabled, 'available_static_after_install': avail, 'positives': len(pos), 'pos_matched': len(pos) - len(miss),
       'negatives': len(neg), 'neg_matched': len(fp), 'frames': len(F), 'frames_matched': len(F) - len(fmiss), 'eval_s': round(dt, 2),
       'miss_sample': miss[:5], 'fp_sample': fp[:15]}
print(json.dumps(res, ensure_ascii=False, indent=1))
ok = 'guardian_locked_search_compat' in enabled and 'guardian_locked_frames_compat' in enabled and not miss and not fmiss and not fp
print('PASS' if ok else 'FAIL', 'Chromium DNR compat layer: admitted, all locked-term routes matched pre-request, no negative matched')
sys.exit(0 if ok else 1)
