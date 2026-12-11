"""Actual Chromium DOM events with synthetic local HTML and mocked browser extension bridge; no live website requests."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'extension' if (ROOT/'extension').is_dir() else ROOT/'Extension/Resources'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'],timeout=8000)
    page=browser.new_page();page.route('**/*',lambda r:r.abort()); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content('''<form role="search" action="/search" id="search"><input type="search" name="q" id="q"><input type="search" name="query" id="q2"><button id="go">Search</button></form>
      <form id="mixed" role="search"><input type="search" id="mixedq"><input type="password" id="pw"><button id="mixedgo">Search</button></form>
      <form id="email"><input type="email" id="em"><button id="emailgo">Send</button></form>
      <textarea id="comment" placeholder="Write a comment"></textarea><a id="link" href="https://example.invalid/search?q=adult">Search results</a>''')
    page.evaluate('''()=>{window.messages=[];window.submissions=[];let bridge={runtime:{sendMessage(m,cb){messages.push(m);cb?.();return Promise.resolve({ok:true})}}};if(LOCATION_IS_BASAR)globalThis.browser=bridge;else globalThis.chrome=bridge;for(const f of document.forms)f.addEventListener('submit',e=>{submissions.push(f.id);e.preventDefault()});}'''.replace('LOCATION_IS_BASAR','true' if 'Extension/Resources' in str(R) else 'false'))
    for name in ('locked_search_data.js','locked_search.js','search_routes.js'):page.add_script_tag(path=str(R/name))
    # Test injection into about:blank only: remove scheme check in fixture, not in shipped code.
    page.add_script_tag(content=(R/'search_guard.js').read_text().replace("if(!/^https?:$/.test(location.protocol))return;",''))
    page.locator('#q').fill('weather forecast');page.locator('#q2').fill('adult');assert page.evaluate('messages.length')==0
    page.locator('#go').click();assert page.evaluate('messages.length')==1 and page.evaluate('submissions.length')==0
    page.locator('#q2').fill('mountain scenery');page.locator('#go').click();assert page.evaluate('submissions')==['search']
    page.locator('#q').fill('adult');page.locator('#q').press('Enter');assert page.evaluate('messages.length')==2
    page.locator('#mixedq').fill('adult');page.locator('#pw').fill('synthetic-password');page.locator('#mixedgo').click();assert page.evaluate('messages.length')==2 and page.evaluate('submissions').count('mixed')==1
    page.locator('#em').fill('adult@example.invalid');page.locator('#emailgo').click();assert page.evaluate('messages.length')==2
    page.locator('#comment').fill('adult');page.locator('#comment').press('Enter');assert page.evaluate('messages.length')==2
    page.locator('#link').click();assert page.evaluate('messages.length')==3
    assert page.evaluate('messages.every(m=>Object.keys(m).length===1&&m.type==="lockedSearchRedirect")')
    assert not errors,errors
    print('PASS Chromium shared DOM guard: multiple search fields, click, Enter, direct result link, neutral submission, sensitive forms/comments excluded, no query payload. Mock bridge, not installed extension.')
    browser.close()
