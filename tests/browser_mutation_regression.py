"""Chromium mutation fixtures: no installed-extension or zero-prepaint claim."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'extension' if (ROOT/'extension').is_dir() else ROOT/'Extension/Resources'
CASES=[
 ('remove separator','<p><span>po</span><span id="sep">weather</span><span>rn</span></p>',"document.querySelector('#sep').remove()",'blocked'),
 ('add suffix','<p><span>po</span><span id="tail"></span></p>',"document.querySelector('#tail').textContent='rn'",'blocked'),
 ('replace fragment','<p><span>po</span><span id="tail">sky</span></p>',"document.querySelector('#tail').firstChild.data='rn'",'blocked'),
 ('shadow text update','<div id="host"></div>',"document.querySelector('#host').shadowRoot.firstChild.data='porn'",'blocked'),
 ('private field update','<form><input id="secret" type=password value="weather"></form>',"document.querySelector('#secret').value='porn'",'ready'),
 ('neutral sibling update','<p><span>wea</span><span id="tail">sky</span></p>',"document.querySelector('#tail').textContent='ther'",'ready'),
 ('private scope becomes public','<p><span>po</span><span id="tail" contenteditable>rn</span></p>',"document.querySelector('#tail').removeAttribute('contenteditable')",'blocked'),
]
def main():
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'],timeout=10000)
  try:
   for label, markup, action, expected in CASES:
    page=b.new_page(); errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(markup)
    if label=='shadow text update':
     page.evaluate("document.querySelector('#host').attachShadow({mode:'open'}).textContent='weather'")
    for asset in ['locked_search_data.js','locked_search.js']:page.add_script_tag(path=str(R/asset))
    page.add_script_tag(content=(R/'personal_topic.js').read_text().replace(" || !/^https?:$/.test(location.protocol)",''))
    page.wait_for_selector('html[data-guardian-topic-state="ready"]',state='attached',timeout=5000)
    page.evaluate(action)
    page.wait_for_selector(f'html[data-guardian-topic-state="{expected}"]',state='attached',timeout=5000)
    page.wait_for_timeout(100)
    assert page.locator('html').get_attribute('data-guardian-topic-state')==expected,label
    assert not errors,errors
    print('PASS',label,expected,flush=True)
    page.close()
  finally:b.close()
if __name__=='__main__':main()
