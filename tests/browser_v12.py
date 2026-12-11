"""Local DOM/CSS fixture, not an installed extension or file:// test."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'],timeout=8000);page=b.new_page()
 page.set_content('<html><body><div id="bg" style="background-image:url(data:image/png;base64,AAAA)"></div><svg><image id="svg"/></svg><input type="image" id="input"><img id="approved" data-gd-ok="1"></body></html>');page.add_style_tag(path=str(ROOT/'extension/content.css'));assert page.locator('#bg').evaluate('e=>getComputedStyle(e).backgroundImage')=='none';assert page.locator('#svg').evaluate('e=>getComputedStyle(e).visibility')=='hidden';assert page.locator('#input').evaluate('e=>getComputedStyle(e).visibility')=='hidden';page.evaluate("document.documentElement.setAttribute('data-gd-media-mode','metadata')");assert page.locator('#bg').evaluate('e=>getComputedStyle(e).backgroundImage')!='none';page.evaluate("document.documentElement.setAttribute('data-gd-pending','1')");assert page.locator('#approved').evaluate('e=>getComputedStyle(e).visibility')=='hidden';assert page.locator('#input').evaluate('e=>getComputedStyle(e).visibility')=='hidden';assert page.locator('#bg').evaluate('e=>getComputedStyle(e).backgroundImage')=='none';b.close()
 print('PASS strict CSS background/SVG/input gate; explicit reduced-coverage mode restores background; pending transition hides approved media')
