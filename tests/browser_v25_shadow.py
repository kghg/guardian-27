"""Real Chromium DOM fixture, not installed extension or prepaint proof."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'extension' if (ROOT/'extension').is_dir() else ROOT/'Extension/Resources'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'],timeout=10000)
    cases=[('ordinary form text', '<form><p>porn</p></form>', '', 'blocked'),
           ('private field value','<form><input type=password value="porn"></form>', '', 'ready'),
           ('open shadow','<div id="host"></div>', "document.querySelector('#host').attachShadow({mode:'open'}).textContent='porn'",'blocked'),
           ('public attribute','<div title="porn">weather</div>', '', 'blocked'),
           ('spaced text','<p>p o r n</p>', '', 'blocked'),
           ('late shadow','<div id="host"></div>', 'late', 'blocked')]
    for name,markup,action,expected in cases:
        page=browser.new_page(); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content(markup)
        if action and action!='late':page.evaluate(action)
        for asset in ['locked_search_data.js','locked_search.js']: page.add_script_tag(path=str(R/asset))
        page.add_script_tag(content=(R/'personal_topic.js').read_text().replace(" || !/^https?:$/.test(location.protocol)",''))
        if action=='late':
            page.wait_for_selector('html[data-guardian-topic-state="ready"]',state='attached',timeout=6000)
            page.evaluate("document.querySelector('#host').attachShadow({mode:'open'}).textContent='porn'")
        page.wait_for_selector(f'html[data-guardian-topic-state="{expected}"]',state='attached',timeout=7000)
        assert not errors,errors
        print('PASS',name,expected); page.close()
    # Capture a genuine browser event in an already discovered shadow root.
    page=browser.new_page();page.set_content('<div id="host"></div>');page.evaluate('''()=>{window.messages=[];globalThis.chrome={runtime:{id:'fixture',onMessage:{addListener(){}},sendMessage(m,cb){messages.push(m);cb?.();}}};const s=document.querySelector('#host').attachShadow({mode:'open'});s.innerHTML='<form role="search"><input type="search" name="q"><button>Search</button></form>';s.querySelector('form').addEventListener('submit',e=>{window.submitted=true;e.preventDefault();});}''')
    for name in ['locked_search_data.js','locked_search.js','search_routes.js']:page.add_script_tag(path=str(R/name))
    page.add_script_tag(content=(R/'personal_topic.js').read_text().replace(" || !/^https?:$/.test(location.protocol)",''))
    page.add_script_tag(content=(R/'search_guard.js').read_text().replace("if(!/^https?:$/.test(location.protocol))return;",''))
    page.wait_for_selector('html[data-guardian-topic-state="ready"]',state='attached',timeout=6000)
    page.locator('input').fill('porn');page.locator('input').press('Enter');assert page.evaluate('messages.length')==1 and not page.evaluate('!!window.submitted')
    print('PASS open shadow search submission cancelled, no query payload');browser.close()
