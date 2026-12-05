from pathlib import Path
from playwright.sync_api import sync_playwright
import re,shutil,json
root=Path(__file__).resolve().parents[1]
def inline(path):
 s=path.read_text();scripts=[]
 def script(m):scripts.append('<script>'+ (path.parent/m[1]).read_text()+'</script>');return ''
 s=re.sub(r'<script defer src="([^\"]+)"></script>',script,s)
 s=re.sub(r'<link rel="stylesheet" href="([^\"]+)">',lambda m:'<style>'+ (path.parent/m[1]).read_text()+'</style>',s)
 return s.replace('</body>',''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(inline(root/'services.html'));assert page.locator('.service-record:visible').count()==58
 page.locator('#svccat').select_option('Aviation');assert page.locator('.service-record:visible').count()==13
 page.locator('#svcq').fill('121.5 MHz');assert page.locator('.service-record:visible').count()==2
 page.locator('#svcclear').click();page.locator('#svcq').fill('160.65 MHz');assert page.locator('.service-record[href="bands/marine-ch01-coast.html"]:visible').count()==1;assert page.locator('.service-record[href="bands/marine-ch01.html"]:visible').count()==0
 page.locator('#svcq').fill('nonsense');assert page.locator('.service-record:visible').count()==0
 page.locator('#svcclear').click();page.evaluate('scrollTo(0,0)');page.screenshot(path=str(root.parent/'rf-atlas-v05-services.png'))
 assert page.locator('#marinegrid tbody tr').count()==15;assert page.locator('#gmdssgrid tbody tr').count()==6
 page.locator('#marine-channels').scroll_into_view_if_needed();page.screenshot(path=str(root.parent/'rf-atlas-v05-marine.png'))
 page.set_content(inline(root/'bands/marine-ch70.html'));assert '156.525 MHz' in page.locator('.bigfreq').inner_text();assert 'no voice' in page.locator('main').inner_text()
 page.set_content(inline(root/'services.html'));page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),page.evaluate('document.documentElement.scrollWidth');assert not errors,errors
 b.close();print('Services browser PASS: category and frequency filtering, separate duplex legs, tables, detail and mobile width.')
