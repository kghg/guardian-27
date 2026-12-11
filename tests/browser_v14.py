from pathlib import Path
from playwright.sync_api import sync_playwright
import os,threading,http.server
ROOT=Path(__file__).resolve().parents[1]
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(b'<html><body></body></html>')
 def log_message(self,*args):pass
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'],timeout=8000)
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
 try:
  page=b.new_page();page.set_content('''<form role="search" action="/search"><input type="search" id="q"><button id="go">Search</button></form><form action="/search"><input id="login" type="text" autocomplete="username" placeholder="Search"><input type="password"><button id="loginGo">Search</button></form><form role="search"><input id="pay" autocomplete="cc-number" placeholder="Search"><button id="payGo">Search</button></form><form role="search"><input id="amb1" type="search"><input id="amb2" type="search"><button id="ambGo">Search</button></form><div role="search"><input aria-label="بحث" id="global"><button id="globalGo" aria-label="بحث">Go</button></div>''')
  page.evaluate('''()=>{window.messages=[];window.chrome={runtime:{sendMessage(m,cb){messages.push(m);cb?.();}}};for(const f of document.forms)f.addEventListener('submit',e=>e.preventDefault());}''')
  for f in ['locked_search_data.js','locked_search.js']:page.add_script_tag(path=str(ROOT/'extension'/f))
  page.add_script_tag(content=(ROOT/'extension/search_guard.js').read_text().replace("if(!/^https?:$/.test(location.protocol))return;",''))
  for field,button in [('login','loginGo'),('pay','payGo'),('amb1','ambGo')]:
   page.locator('#'+field).fill('adult');page.locator('#'+button).click();assert page.evaluate('messages.length')==0
  page.locator('#q').fill('adult');page.locator('#go').click();assert page.evaluate('messages.length')==1
  page.locator('#global').fill('adult');page.locator('#globalGo').click();assert page.evaluate('messages.length')==2
  print('PASS browser DOM fixture: private fields excluded and explicit search; protocol gate removed in test-only copy. Mock transport.')
  try:page.goto('http://127.0.0.1:'+str(server.server_port))
  except Exception as e:
   if 'ERR_BLOCKED_BY_ADMINISTRATOR' not in str(e):raise
   print('NOT RUN: durable IndexedDB vault browser test; administrator navigation policy')
  else:
   page.add_script_tag(path=str(ROOT/'extension/device_vault.js'))
   assert page.evaluate("""async()=>{const v=GuardianVault.create();let denied=false;try{await v.get(false)}catch{denied=true}if(!denied)return false;const a=await v.get(true);let exported=false;try{await crypto.subtle.exportKey('raw',a);exported=true}catch{}const c=await GuardianVault.create().get(false);const msg=new Uint8Array([1,2,3]);const x=new Uint8Array(await crypto.subtle.sign('HMAC',a,msg)),y=new Uint8Array(await crypto.subtle.sign('HMAC',c,msg));return !exported&&x.every((e,i)=>e===y[i]);}""")
   page.reload();page.add_script_tag(path=str(ROOT/'extension/device_vault.js'));assert page.evaluate("""async()=>!(await GuardianVault.create().get(false)).extractable""")
   print('PASS browser durable nonextractable IndexedDB key (ordinary origin fixture, not installed extension).')
 finally:server.shutdown();server.server_close();b.close()
