"""Offline actual Chromium DOM fixtures, no extension or live website.
Uses about:blank, substitutes only protocol/host guards in a test copy of content.js.
No navigation/network or policy circumvention; mock broker, not AI accuracy or pre-injection proof.
"""
import os,sys,base64,io,json,subprocess,tempfile
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]

def png(color):
 b=io.BytesIO();Image.new('RGB',(16,16),color).save(b,format='PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()

def video():
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)/'test.webm';subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=c=blue:size=32x32:rate=5:duration=0.6','-c:v','libvpx-vp9','-threads','1',str(p)],check=True,timeout=10);return 'data:video/webm;base64,'+base64.b64encode(p.read_bytes()).decode()

BLUE=png('blue');RED=png('red');VIDEO=video()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'],timeout=8000)
 for host,css,tag in [('www.reddit.com','reddit.css','<article'),('x.com','x.css','<article data-testid="tweet"')]:
  page=b.new_page();page.set_content(f'<html><body>{tag} id="unit">neutral fixture<img id="im" width="16" height="16" src="{BLUE}"></article><video id="vid" src="{VIDEO}" width="32" height="32" preload="auto"></video></body></html>')
  page.add_style_tag(path=str(ROOT/'extension/content.css'));page.add_style_tag(path=str(ROOT/'extension'/css))
  assert page.locator('#im').evaluate('e=>getComputedStyle(e).visibility')=='hidden'
  assert page.locator('#vid').evaluate('e=>getComputedStyle(e).visibility')=='hidden'
  page.evaluate('''({blue,red,video})=>{window.__delay=50;window.__calls=0;window.__imageBusy=1;window.__pending=[];window.__policy=null;window.chrome={runtime:{lastError:null,sendMessage(m,cb){window.__calls++;if(m.type==='status'){cb({enabled:true,runtimeMode:'local-ai'});return;}if(m.type==='imageUrl'&&window.__imageBusy-->0){cb({decision:'unknown',retryable:true});return;}const response=m.type==='text'?{decision:m.text.includes('DENIED')?'block':'allow'}:m.type==='imageUrl'?{decision:m.src===red?'block':'allow',render_data:blue}:m.type==='videoUrl'?{decision:'allow',render_data:video}:{decision:'unknown'};setTimeout(()=>cb(response),window.__delay);},onMessage:{addListener(f){window.__policy=f;}}}};}''',{'blue':BLUE,'red':RED,'video':VIDEO})
  source=(ROOT/'extension/content.js').read_text().replace("if(!/^https?:$/.test(location.protocol))return;",'').replace('const host=location.hostname;',f'const host={json.dumps(host)};')
  page.add_script_tag(path=str(ROOT/"extension/adapters.js"));page.add_script_tag(content=source)
  page.wait_for_function("document.querySelector('#unit').hasAttribute('data-gd-clear')",timeout=4000)
  page.wait_for_function("document.querySelector('#im').hasAttribute('data-gd-ok')",timeout=4000)
  page.wait_for_function("document.querySelector('#vid').hasAttribute('data-gd-ok')",timeout=4000)
  assert page.locator('#vid').evaluate('e=>e.paused&&e.muted&&e.controls')
  page.evaluate('''({red,blue})=>{window.__delay=250;const i=document.querySelector('#im');i.src=blue;document.querySelector('#unit').firstChild.nodeValue='neutral modified';setTimeout(()=>{i.src=red;document.querySelector('#unit').firstChild.nodeValue='DENIED marker';},20);}''',{'red':RED,'blue':BLUE})
  page.wait_for_timeout(800)
  assert not page.locator('#unit').evaluate("e=>e.hasAttribute('data-gd-clear')")
  assert not page.locator('#im').evaluate("e=>e.hasAttribute('data-gd-ok')")
  # Forged DOM markers on denied fixtures must be removed after observer delivery.
  page.evaluate("document.querySelector('#im').setAttribute('data-gd-ok','1');document.querySelector('#unit').setAttribute('data-gd-clear','1');document.documentElement.setAttribute('data-gd-disabled','1')")
  page.wait_for_timeout(80)
  assert not page.locator('#im').evaluate("e=>e.hasAttribute('data-gd-ok')")
  assert not page.locator('#unit').evaluate("e=>e.hasAttribute('data-gd-clear')")
  assert not page.locator('html').evaluate("e=>e.hasAttribute('data-gd-disabled')")
  page.evaluate("document.querySelector('#vid').setAttribute('poster','"+RED+"')")
  page.wait_for_timeout(40)
  assert not page.locator('#vid').evaluate("e=>e.hasAttribute('data-gd-ok')")
  print(host,'offline fixture PASS: initial hold, transient busy retry, approved image/video, stale text/image, poster revision, forged marker repair (MOCK broker)')
  page.close()
 b.close()
