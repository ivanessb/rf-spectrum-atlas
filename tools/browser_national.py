from pathlib import Path
from playwright.sync_api import sync_playwright
import re, shutil
root=Path(__file__).resolve().parents[1]
def inline(path):
 s=path.read_text();scripts=[]
 def script(m):scripts.append('<script>'+ (path.parent/m[1]).read_text()+'</script>');return ''
 s=re.sub(r'<script defer src="([^"]+)"></script>',script,s)
 s=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:'<style>'+ (path.parent/m[1]).read_text()+'</style>',s)
 return s.replace('</body>',''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(inline(root/'national.html'));page.wait_for_selector('#nrows tr');assert page.locator('#nrows tr').count()==7
 page.locator('#nkind').select_option('allocation');assert page.locator('#nrows tr').count()==4
 page.locator('#nsearch').fill('3.76 GHz');assert page.locator('#nrows tr').count()==1;assert '3760-3800' in page.locator('#nrows a').first.get_attribute('href')
 page.locator('#nsearch').fill('145.5 MHz');assert page.locator('#nrows tr').count()==0;assert 'unknown' in page.locator('#nstatus').inner_text()
 page.locator('#nclear').click();page.locator('#npriority').select_option('secondary');assert page.locator('#nrows tr').count()==2
 page.locator('#nclear').click();page.screenshot(path=str(root.parent/'rf-atlas-v05-national.png'),full_page=True)
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.set_content(inline(root/'allocations/ro-3600-3760.html'));assert page.locator('h1').inner_text()=='3.6 GHz – 3.76 GHz';assert not errors,errors
 b.close();print('National Chromium PASS: counts, kind, half-open boundary, unknown frequency, priority, mobile width and detail rendering.')
