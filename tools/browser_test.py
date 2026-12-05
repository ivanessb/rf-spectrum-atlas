"""Offline Chromium smoke test with real generated assets inlined."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import re, shutil
root=Path(__file__).resolve().parents[1]
def inline(path):
 s=path.read_text();scripts=[]
 def script(m):
  scripts.append('<script>'+ (path.parent/m[1]).read_text()+'</script>');return ''
 s=re.sub(r'<script defer src="([^"]+)"></script>',script,s)
 s=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:'<style>'+ (path.parent/m[1]).read_text()+'</style>',s)
 return s.replace('</body>',''.join(scripts)+'</body>')

with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_default_timeout(4000)
 page.set_content(inline(root/'index.html'));page.wait_for_selector('.entry');assert page.locator('.entry').count()==221
 page.locator('#none').click();assert page.locator('.entry').count()==0
 page.locator('#categories input[value="Amateur radio"]').check();assert page.locator('.entry').count()>20
 page.locator('#search').fill('145.500 MHz');assert page.locator('.entry').count()==2
 assert page.locator('.entry[href="bands/2m.html"]').count()==1
 page.locator('#reset').click();page.locator('#scope').select_option('EU harmonisation / check Romanian implementation');assert page.locator('.entry').count()==11
 page.locator('#reset').click();page.locator('#bandstrip button[data-id="hf"]').click();assert page.locator('#rangeLabel').inner_text()=='3 MHz — 30 MHz'
 page.locator('#reset').click();page.screenshot(path=str(root.parent/'rf-atlas-v06-preview.png'),full_page=False)
 for id in ['2m','20m']:
  page.set_content(inline(root/'bands'/f'{id}.html'));assert page.locator('.segment-legend').count()==1
  if id=='2m':page.screenshot(path=str(root.parent/'rf-atlas-v06-2m.png'),full_page=True)
 assert not errors,errors
 browser.close();print('Browser smoke PASS: catalogue, categories, frequency lookup, scope, range, link target and detail charts (inlined assets).')
