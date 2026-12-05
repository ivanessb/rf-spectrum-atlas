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
 b=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(inline(root/'lora.html'))
 assert page.locator('#ltoa').inner_text()=='377.856 ms';assert page.locator('.lora-chart-row').count()==8;assert page.locator('#lfootprint').get_attribute('data-fits')=='false'
 page.locator('#lppm').fill('0');assert page.locator('#lfootprint').get_attribute('data-fits')=='true';assert '750 Hz' in page.locator('#lfootprint').inner_text()
 page.locator('#lsf').select_option('5');assert page.locator('#ltoa').inner_text()!='—';page.locator('#lldro').select_option('on');assert 'separate low-SF' in page.locator('#lerror').inner_text()
 page.locator('#lldro').select_option('auto');page.locator('#lprofile').select_option('mt-eu');assert page.locator('#lcenter').input_value()=='869.525';assert page.locator('#lbw').input_value()=='250000'
 page.locator('#lbytes').fill('256');assert page.locator('#ltoa').inner_text()=='—';page.locator('#lbytes').fill('32');assert page.locator('#ltoa').inner_text()!='—'
 page.locator('#loraq').fill('TCXO');assert page.locator('.lora-article-card:visible').count()==1;page.locator('#loraq').fill('');page.locator('#loragroup').select_option('Hardware');assert page.locator('.lora-article-card:visible').count()==4;page.locator('#loragroup').select_option('');assert page.locator('.lora-article-card:visible').count()==24
 page.locator('#lppm').fill('1');page.locator('#lprofile').select_option('mc-ro');page.evaluate('scrollTo(0,0)');page.screenshot(path=str(root.parent/'rf-atlas-v06-lora.png'))
 page.locator('#lora-lab').scroll_into_view_if_needed();page.screenshot(path=str(root.parent/'rf-atlas-v06-lab.png'))
 page.locator('#profiles').scroll_into_view_if_needed();page.screenshot(path=str(root.parent/'rf-atlas-v06-profiles.png'))
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),page.evaluate('document.documentElement.scrollWidth');assert not errors,errors
 page.set_content(inline(root/'lora'/'sx126x.html'));assert 'SX1261 and SX1262' in page.locator('h1').inner_text();assert not errors,errors
 b.close();print('LoRa browser PASS: profiles, SF5/6, invalid inputs, duty/footprint results, article filters, detail, mobile layout.')
