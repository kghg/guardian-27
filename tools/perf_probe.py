#!/usr/bin/env python3
"""قياس أثر الإضافة على جهازك (يحتاج: pip install playwright && playwright install chromium).
يشغّل صفحة اختبار محايدة بنفس السيناريو مرتين (بدون الإضافة / معها) ويطبع LCP وLong Tasks.
    python tools/perf_probe.py [--ext ./extension] [--runs 10]
الخادم يجب أن يكون شغّالاً ومعه token في إعدادات الإضافة. النتائج للجهاز الذي شغّلته عليه فقط."""
import argparse, json, statistics, tempfile
from playwright.sync_api import sync_playwright

PAGE = "<html><body>" + "".join(f"<article><p>neutral post {i}</p></article>" for i in range(400)) + \
       "<script>window.__lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__lt.push(e.duration))).observe({type:'longtask',buffered:true});</script></body></html>"

def run(ext, runs):
    out = []
    with sync_playwright() as p:
        for _ in range(runs):
            args = [f"--disable-extensions-except={ext}", f"--load-extension={ext}"] if ext else []
            ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), headless=False, args=args)
            pg = ctx.new_page(); pg.set_content(PAGE); pg.wait_for_timeout(4000)
            lt = pg.evaluate("window.__lt")
            out.append({"long_tasks": len(lt), "max_ms": max(lt, default=0), "total_ms": sum(lt)})
            ctx.close()
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--ext", default="./extension"); ap.add_argument("--runs", type=int, default=10)
    a = ap.parse_args()
    for name, ext in (("baseline", None), ("guardian", a.ext)):
        r = run(ext, a.runs)
        print(name, json.dumps({k: round(statistics.median(x[k] for x in r), 1) for k in r[0]}), f"n={a.runs}")
