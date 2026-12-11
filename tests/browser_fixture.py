"""Browser fixture: real Chromium DOM/CSS, MOCK extension bridge, no real site/network or model."""
import os, sys, base64, io
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
buf=io.BytesIO();Image.new('RGB',(12,12),'blue').save(buf,format='PNG');DATA='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'],timeout=8000)
 for host,css,tag in [('www.reddit.com','reddit.css','<article'),('x.com','x.css','<article data-testid="tweet"')]:
  page=browser.new_page(); page.route('**/*',lambda route:route.fulfill(status=200,content_type='text/html',body=f'<html><body>{tag} id="unit">neutral text<img id="im" src="{DATA}"></article><video id="vid" autoplay></video></body></html>'))
  page.add_init_script(script='''window.__delay=100; window.__reply='allow'; window.chrome={runtime:{lastError:null,sendMessage(m,cb){let d=m.type==='status'?{enabled:true}:m.type==='text'?{decision:window.__reply}:{decision:window.__reply,render_data:''' + repr(DATA)+ '''};setTimeout(()=>cb(d),window.__delay);},onMessage:{addListener(){}}}};''')
  page.goto('https://'+host+'/fixture');page.add_style_tag(path=str(ROOT/'extension/content.css'));page.add_style_tag(path=str(ROOT/'extension'/css));page.add_script_tag(path=str(ROOT/'extension/adapters.js'));page.add_script_tag(path=str(ROOT/'extension/content.js'))
  page.wait_for_function("document.querySelector('#unit').hasAttribute('data-gd-clear')",timeout=4000)
  page.wait_for_function("document.querySelector('#im').hasAttribute('data-gd-ok')",timeout=4000)
  assert page.locator('#vid').evaluate("e=>getComputedStyle(e).visibility")=='hidden'
  page.evaluate("window.__reply='block';document.querySelector('#unit').firstChild.nodeValue='changed neutral fixture'")
  page.wait_for_timeout(400)
  assert not page.locator('#unit').evaluate("e=>e.hasAttribute('data-gd-clear')")
  print(host,'fixture PASS (MOCK bridge, post-injection)');page.close()
 browser.close()
