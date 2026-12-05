"""Offline browser regression for all new RF models, search and small-screen layout."""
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
    b=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(inline(root/'calculators.html'))
    assert page.locator('.rf-card:visible').count()==27
    assert page.locator('.rf-error:visible').count()==0
    assert page.locator('[data-output]').evaluate_all('(xs)=>xs.every(x=>x.textContent!=="—"&&x.textContent!=="NaN")')
    page.screenshot(path=str(root.parent/'rf-atlas-v07-tools.png'))
    page.locator('#rf-group').select_option('Receiver engineering');assert page.locator('.rf-card:visible').count()==3
    page.locator('#rf-search').fill('cascade');assert page.locator('.rf-card:visible').count()==1
    page.locator('#rf-search').fill('none-match');assert page.locator('.rf-card:visible').count()==0
    page.locator('#rf-search').fill('');page.locator('#rf-group').select_option('')
    vswr=page.locator('#vswr');vswr.locator('input').fill('3');assert vswr.locator('[data-output="reflected"]').inner_text()=='25';vswr.locator('input').fill('1');assert vswr.locator('[data-output="returnLoss"]').inner_text()=='∞';vswr.locator('input').fill('0');assert vswr.locator('.rf-error').is_visible();assert vswr.locator('[data-output="reflected"]').inner_text()=='—';vswr.locator('.rf-reset').click();assert not vswr.locator('.rf-error').is_visible();assert vswr.locator('input').input_value()=='2'
    page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.set_viewport_size({'width':1100,'height':900});page.set_content(inline(root/'tools-rf'/'lmatch.html'));assert page.locator('.rf-card').count()==1;assert page.locator('[data-output="q"]').inner_text()=='1.7320508';page.screenshot(path=str(root.parent/'rf-atlas-v07-matching.png'))
    page.set_content(inline(root/'tools-rf'/'cascade.html'));assert page.locator('[data-output="nf"]').inner_text()!='—';page.screenshot(path=str(root.parent/'rf-atlas-v07-noise.png'))
    assert not errors,errors;b.close();print('RF toolbox browser PASS: 27 defaults, group/search, invalid input, reset, infinity, standalone and mobile layout (inlined assets).')
