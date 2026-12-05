"""Chromium smoke: actual assets with an inlined fallback for restricted environments."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import re, shutil
ROOT=Path(__file__).resolve().parents[1]
def inline(path):
 s=path.read_text();scripts=[]
 def script(m):scripts.append('<script>'+ (path.parent/m[1]).read_text()+'</script>');return ''
 s=re.sub(r'<script defer src="([^\"]+)"></script>',script,s)
 s=re.sub(r'<link rel="stylesheet" href="([^\"]+)">',lambda m:'<style>'+ (path.parent/m[1]).read_text()+'</style>',s)
 return s.replace('</body>',''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(inline(ROOT/'search.html'))
 assert page.locator('.search-hit').count()==30;assert '321 matching' in page.locator('#global-count').inner_text();page.locator('#global-more').click();assert page.locator('.search-hit').count()==60
 page.locator('#global-query').fill('145.500 MHz');assert page.locator('.search-hit[href="bands/2m.html"]').count()==1
 page.locator('#global-query').fill('FT8');page.locator('#global-category').select_option('SDR signals');assert page.locator('.search-hit[href="signals/ft8.html"]').count()==1
 page.locator('#global-query').fill('<img src=x onerror=alert(1)>');assert page.locator('.search-hit').count()==0
 page.locator('#global-category').select_option('');page.locator('#global-query').fill('noise figure');assert page.locator('.search-hit').count()>1
 page.screenshot(path=str(ROOT.parent/'rf-atlas-v09-search.png'))
 page.locator('#theme').click();assert page.locator('html').get_attribute('data-theme')=='light';assert page.locator('#theme').get_attribute('aria-pressed')=='true'
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.screenshot(path=str(ROOT.parent/'rf-atlas-v09-mobile.png'))
 page.set_viewport_size({'width':1440,'height':1000});page.set_content(inline(ROOT/'index.html'));assert page.locator('nav a[href="./search.html"]').count()==1;assert page.locator('.entry').count()==221;page.screenshot(path=str(ROOT.parent/'rf-atlas-v09-home.png'))
 assert not errors,errors;b.close();print('Release browser PASS: search, pagination, frequency, category, text injection, theme, mobile, catalogue navigation (inlined assets).')
