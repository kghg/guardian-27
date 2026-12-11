"""Real Chromium rendering with mock broker; verifies no media messages in both rules modes."""
import os,json,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PIX='data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
source=(ROOT/'extension/content.js').read_text().replace("if(!/^https?:$/.test(location.protocol))return;",'').replace('const host=location.hostname;', 'const host="x.com";')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'],timeout=8000)
 for mode in ('strict','metadata'):
  page=b.new_page();page.set_content(f'<article data-testid="tweet" id="safe">neutral fixture<img id="image" src="{PIX}"></article><article data-testid="tweet" id="blocked">DENIED marker<img src="{PIX}"></article><video id="video"></video>')
  # V26 added a fail-closed page-level topic gate (content.css) that personal_topic.js releases with
  # data-guardian-topic-state="ready". This fixture does not load personal_topic.js, so mark the page as
  # topic-cleared explicitly; otherwise html is visibility:hidden and every child inherits it (Rev M/N failure).
  page.evaluate("document.documentElement.setAttribute('data-guardian-topic-state','ready')")
  for css in ('content.css','x.css'):page.add_style_tag(path=str(ROOT/'extension'/css))
  page.evaluate('''mode=>{window.calls=[];window.chrome={runtime:{lastError:null,sendMessage(m,cb){window.calls.push(m.type);if(m.type==='status')cb({enabled:true,runtimeMode:'rules-only',mediaMode:mode});else cb({decision:m.text?.includes('DENIED')?'block':'allow'});},onMessage:{addListener(){}}}};}''',mode)
  page.add_script_tag(path=str(ROOT/'extension/adapters.js'));page.add_script_tag(content=source)
  page.wait_for_function("document.querySelector('#safe').hasAttribute('data-gd-clear')",timeout=4000)
  assert page.locator('#image').evaluate('e=>getComputedStyle(e).visibility')==('hidden' if mode=='strict' else 'visible')
  assert page.locator('#blocked').evaluate('e=>getComputedStyle(e).opacity')=='0'
  page.evaluate("document.querySelector('#safe').firstChild.nodeValue='DENIED edited';")
  page.wait_for_function("!document.querySelector('#safe').hasAttribute('data-gd-clear')",timeout=4000)
  page.wait_for_timeout(80)
  calls=page.evaluate('window.calls');assert set(calls)<= {'text','status'},calls
  print(f'PASS rules-only {mode}: no media messages, text gate and revision; {len(calls)} broker messages (MOCK broker)')
  page.close()
 b.close()
