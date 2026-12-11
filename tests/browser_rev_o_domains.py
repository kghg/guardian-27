"""Rev O: real Chromium admission + matching of the public-list DNR layers (no network; testMatchOutcome).
Exits 0 on PASS. Also prints extension service-worker startup time."""
import json, os, random, sys, tempfile, time
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[1]; EXT = Path(os.environ.get("EXT", R / "extension"))
def names(f): return [l.strip() for l in (R / "policy/domain_public" / f).read_text().splitlines() if l.strip() and not l.startswith("#")]
random.seed(5)
adult, byp = names("adult_public.txt"), names("bypass.txt")
pos = [f"https://{d}/" for d in random.sample(adult, 400)] + [f"https://www.{d}/x" for d in random.sample(adult, 100)] + [f"https://{d}/" for d in random.sample(byp, 150)]
neg = ["https://www.google.com/", "https://www.youtube.com/watch?v=abc", "https://github.com/", "https://en.wikipedia.org/wiki/Art",
       "https://www.bbc.co.uk/news", "https://www.amazon.com/", "https://tailscale.com/", "https://ngrok.com/", "https://ekstrabladet.dk/",
       "https://www.cafepress.com/", "https://suruga-ya.jp/", "https://example.org/" + adult[0]]
chrome = os.environ.get("CHROMIUM", "/usr/bin/chromium")
with tempfile.TemporaryDirectory() as prof, sync_playwright() as p:
    t0 = time.perf_counter()
    ctx = p.chromium.launch_persistent_context(prof, executable_path=chrome, headless=True, args=["--no-sandbox", f"--disable-extensions-except={EXT}", f"--load-extension={EXT}"])
    w = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker"); sw_ms = (time.perf_counter() - t0) * 1000; time.sleep(1.0)
    js = """async(a)=>{const [urls,ty]=a;const out=[];for(const u of urls){const t=await chrome.declarativeNetRequest.testMatchOutcome({url:u,type:ty});out.push(t.matchedRules.map(x=>x.rulesetId))}return out}"""
    enabled = w.evaluate("async()=>await chrome.declarativeNetRequest.getEnabledRulesets()")
    avail = w.evaluate("async()=>await chrome.declarativeNetRequest.getAvailableStaticRuleCount()")
    P = w.evaluate(js, [pos, "main_frame"]); N = w.evaluate(js, [neg, "main_frame"]); F = w.evaluate(js, [pos[::10], "sub_frame"]); IMG = w.evaluate(js, [pos[:20], "image"])
    ctx.close()
blocking = {"adult_public_lists", "bypass_endpoints", "adult_expansion_candidate", "guardian_seed"}
miss = [u for u, m in zip(pos, P) if not (set(m) & blocking)]
fp = [(u, m) for u, m in zip(neg, N) if set(m) & blocking]
fmiss = [u for u, m in zip(pos[::10], F) if not (set(m) & blocking)]
res = {"enabled": enabled, "available_static_after_install": avail, "sw_start_ms": round(sw_ms), "positives": len(pos), "pos_blocked": len(pos) - len(miss),
       "negatives": len(neg), "neg_blocked": len(fp), "frames_blocked": len(F) - len(fmiss), "frames": len(F), "image_subresources_matched": sum(bool(m) for m in IMG),
       "miss_sample": miss[:5], "fp": fp, "exceptions_outcome": dict(zip(neg[-3:-1], N[-3:-1]))}
print(json.dumps(res, indent=1))
ok = {"adult_public_lists", "bypass_endpoints", "domain_exceptions"} <= set(enabled) and not miss and not fp and not fmiss
print("PASS" if ok else "FAIL", "Rev O public-list DNR layers admitted in Chromium; sampled list domains blocked pre-request (main+sub frame); reviewed exceptions and normal sites not blocked")
sys.exit(0 if ok else 1)
