"""Chromium smoke tests for the amateur hub with local assets inlined."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import re,shutil
root=Path(__file__).resolve().parents[1]
def inline(path):
 s=path.read_text();scripts=[]
 def script(m):scripts.append('<script>'+ (path.parent/m[1]).read_text()+'</script>');return ''
 s=re.sub(r'<script defer src="([^\"]+)"></script>',script,s)
 s=re.sub(r'<link rel="stylesheet" href="([^\"]+)">',lambda m:'<style>'+ (path.parent/m[1]).read_text()+'</style>',s)
 return s.replace('</body>',''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(inline(root/'amateur.html'));assert page.locator('#hamlegal tbody tr:visible').count()==43;assert page.locator('#hamrepeaters tbody tr:visible').count()==182
 page.locator('#hamq').fill('70 cm');assert page.locator('#hamlegal tbody tr:visible').count()==5
 page.locator('#hamq').fill('ERP');assert page.locator('#hamlegal tbody tr:visible').count()==2
 page.locator('#hamq').fill('nonsense');assert page.locator('#hamlegal tbody tr:visible').count()==0
 page.locator('#hamq').fill('');page.locator('#hamrq').fill('RV48');assert page.locator('#hamrepeaters tbody tr:visible').count()==1;assert '145.6' in page.locator('#hamrepeaters tbody tr:visible').inner_text()
 page.locator('#hamrq').fill('');page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(root.parent/'rf-atlas-v05-amateur.png'))
 page.set_content(inline(root/'bands/70cm.html'));assert page.locator('.segment-legend').count()==1;assert '125 kHz' in page.locator('main').inner_text();page.screenshot(path=str(root.parent/'rf-atlas-v05-70cm.png'),full_page=False)
 page.set_viewport_size({'width':390,'height':844});page.set_content(inline(root/'amateur.html'));assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),page.evaluate('document.documentElement.scrollWidth');assert not errors,errors
 b.close();print('Amateur browser PASS: power filters, repeater grid search, 70cm chart, mobile width and no JS exceptions.')
