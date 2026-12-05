"""Browser test: inlined local assets, synthetic signal rendering, CSV export."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil,csv,re
def inline(path):
 s=path.read_text(); scripts=[]
 def script(m):
  scripts.append("<script>"+(path.parent/m[1]).read_text()+"</script>");return ""
 s=re.sub(r'<script defer src="([^"]+)"></script>',script,s)
 s=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:"<style>"+(path.parent/m[1]).read_text()+"</style>",s)
 return s.replace("</body>","".join(scripts)+"</body>")
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(inline(root/'sdr.html'));page.wait_for_function("document.querySelector('#sdr-status').textContent.includes('generated')")
 assert page.locator('.sdr-entry:visible').count()==18
 page.locator('#signal-family').select_option('Protocol example');assert page.locator('.sdr-entry:visible').count()==6
 page.locator('#signal-search').fill('FT8');assert page.locator('.sdr-entry:visible').count()==1
 page.locator('#signal-search').fill('');page.locator('#signal-family').select_option('');page.screenshot(path=str(root.parent/'rf-atlas-v08-directory.png'))
 for mode in page.locator('#sdr-mode option').evaluate_all('(xs)=>xs.map(x=>x.value)'):
  page.locator('#sdr-mode').select_option(mode);assert 'generated' in page.locator('#sdr-status').inner_text();assert page.locator('#sdr-model').inner_text();assert 'FFT bin' in page.locator('#sdr-stats').inner_text()
  assert page.locator('#sdr-waterfall').evaluate("c=>new Set(c.getContext('2d').getImageData(0,0,c.width,c.height).data).size>10")
 page.locator('#sdr-mode').select_option('css');page.locator('#sdr-fft').select_option('256');assert '976.563 Hz' in page.locator('#sdr-stats').inner_text();page.locator('#sdr-reset').click();assert page.locator('#sdr-fft').input_value()=='128'
 before=page.locator('#sdr-waterfall').evaluate('c=>c.toDataURL()');page.locator('#sdr-new').click();assert page.locator('#sdr-waterfall').evaluate('c=>c.toDataURL()')!=before
 with page.expect_download() as dl:page.locator('#sdr-export').click()
 download=dl.value;assert download.suggested_filename=='synthetic-css-iq.csv';withpath=download.path();assert Path(withpath).read_text().splitlines()[0]=='sample,time_s,I,Q';assert len(Path(withpath).read_text().splitlines())==1265
 page.locator('#sdr-lab').screenshot(path=str(root.parent/'rf-atlas-v08-lab.png'))
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 assert page.locator('a.sdr-entry[href="signals/qpsk.html"]').count()==1;page.set_content(inline(root/'signals/qpsk.html'));assert page.locator('#sdr-mode').input_value()=='qpsk';assert 'generated' in page.locator('#sdr-status').inner_text()
 page.set_viewport_size({'width':1440,'height':1000});page.locator('#sdr-lab').screenshot(path=str(root.parent/'rf-atlas-v08-qpsk.png'))
 assert not errors,errors;b.close();print('SDR browser PASS: 18 modes, plots, filters, FFT changes, reset, seed, CSV download, standalone page (inlined assets), mobile width.')
