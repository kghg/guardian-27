from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'extension' if (ROOT/'extension').is_dir() else ROOT/'Extension/Resources'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'],timeout=8000)
    page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content('<html><body><p id="bodytext">neutral weather</p><form><input type="password" value="sex"></form></body></html>')
    page.add_style_tag(path=str(R/('content.css' if R.name=='extension' else 'guard.css')))
    # Fixture-only scheme bypass: test DOM semantics without network navigation.
    for name in ['locked_search_data.js','locked_search.js']: page.add_script_tag(path=str(R/name))
    page.add_script_tag(content=(R/'personal_topic.js').read_text().replace(" || !/^https?:$/.test(location.protocol)", ''))
    page.wait_for_selector('html[data-guardian-topic-state="ready"]',state='attached',timeout=5000)
    assert page.locator('body').evaluate('e=>getComputedStyle(e).opacity')=='1'
    page.locator('input').fill('sexual health education')
    page.wait_for_timeout(50)
    assert page.locator('html').get_attribute('data-guardian-topic-state')=='ready'
    page.evaluate("document.querySelector('#bodytext').innerHTML='<span>sex</span><span>ual health education</span>'")
    page.wait_for_selector('html[data-guardian-topic-state="blocked"]',state='attached',timeout=5000)
    assert page.locator('body').evaluate("e=>getComputedStyle(e).opacity==='0'||getComputedStyle(e).display==='none'")
    page.evaluate("document.documentElement.removeAttribute('data-guardian-topic-state')")
    page.wait_for_selector('html[data-guardian-topic-state="blocked"]',state='attached',timeout=5000)
    assert not errors,errors
    b.close()
    print('PASS real Chromium local DOM: neutral, private input ignored, dynamic split text blocked, marker restored. Not an installed extension or prepaint proof.')
