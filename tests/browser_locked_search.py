from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'],timeout=8000)
 page=b.new_page();page.route('https://example.invalid/**',lambda route:route.fulfill(status=200,content_type='text/html',body='''<form action="/search"><input name="q" type="search" id="q"><button id="go">Search</button></form><form id="login"><input name="password" type="password" id="pw"><button id="loginbtn">Login</button></form>'''))
 page.set_content('<form action="/search" role="search"><input name="q" type="search" id="q"><button id="go">Search</button></form><form id="login"><input name="password" type="password" id="pw"><button id="loginbtn">Login</button></form>');page.evaluate('''()=>{window.messages=[];window.chrome={runtime:{sendMessage(m,cb){messages.push(m);cb?.();}}};document.querySelector('#login').addEventListener('submit',e=>e.preventDefault());document.querySelector('form').addEventListener('submit',e=>{window.submitted=true;e.preventDefault();});}''')
 for f in ['locked_search_data.js','locked_search.js']:page.add_script_tag(path=str(ROOT/'extension'/f))
 page.add_script_tag(content=(ROOT/'extension/search_guard.js').read_text().replace("if(!/^https?:$/.test(location.protocol))return;",''))
 page.locator('#q').fill('P0RN');assert page.evaluate('messages.length')==0
 page.locator('#go').click();assert page.evaluate('messages')==[{'type':'lockedSearchRedirect'}];assert not page.evaluate('!!window.submitted')
 page.locator('#q').fill('weather forecast');page.locator('#go').click();assert page.evaluate('window.submitted');assert page.evaluate('messages.length')==1
 page.locator('#pw').fill('adult');page.locator('#loginbtn').click();assert page.evaluate('messages.length')==1
 page.locator('#q').fill('adult');page.locator('#q').press('Enter');assert page.evaluate('messages.length')==2
 print('PASS real Chromium: click, Enter, no on-typing redirect, neutral search, password excluded; mocked extension transport')
 b.close()
