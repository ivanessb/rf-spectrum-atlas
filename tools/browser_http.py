"""Real HTTP/subpath and PWA acceptance gate. Requires Playwright Chromium.
No inlining or mocked network. A blocked browser is a failed gate, not a pass.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright
from release import stage
import shutil

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_): pass

with TemporaryDirectory() as tmp:
    root=Path(tmp); site=root/'rf-spectrum-atlas'
    stage(site,'https://example.invalid/rf-spectrum-atlas/')
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=tmp))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}/rf-spectrum-atlas/'
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox'])
            ctx=browser.new_context(permissions=['clipboard-read','clipboard-write']);page=ctx.new_page()
            page.set_default_timeout(15000);errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
            assert page.goto(base).status==200
            page.wait_for_selector('.entry');assert page.locator('.entry').count()==221
            assert page.locator('.catalogue-table tbody tr').count()==221
            assert page.locator('th[aria-sort="ascending"] button').get_attribute('data-sort')=='low'
            page.locator('button[data-sort="low"]').click()
            assert page.locator('th[aria-sort="descending"] button').get_attribute('data-sort')=='low'
            assert page.locator('.catalogue-table tbody tr').first.locator('.frequency').first.inner_text()=='86 GHz'
            page.locator('button[data-sort="title"]').click()
            assert page.locator('th[aria-sort="ascending"] button').get_attribute('data-sort')=='title'
            # Theme follows browser preference by default; manual choices persist.
            page.emulate_media(color_scheme='dark')
            page.wait_for_function("document.documentElement.dataset.theme === 'dark'")
            assert page.locator('#theme').input_value()=='auto'
            page.emulate_media(color_scheme='light')
            page.wait_for_function("document.documentElement.dataset.theme === 'light'")
            page.locator('#theme').select_option('dark')
            page.reload();assert page.locator('#theme').input_value()=='dark'
            assert page.locator('html').get_attribute('data-theme')=='dark'
            page.goto(base+'search.html');assert page.locator('#theme').input_value()=='dark'
            page.locator('#theme').select_option('auto')
            assert page.locator('html').get_attribute('data-theme')=='light'
            page.goto(base);assert page.locator('#theme').input_value()=='auto'
            page.locator('#none').click();page.locator('#categories input[value="Amateur radio"]').check()
            page.locator('#search').fill('145.500 MHz');page.locator('#share').click()
            page.wait_for_function("document.getElementById('shareStatus').textContent.includes('copied')")
            shared=page.evaluate('navigator.clipboard.readText()');assert shared.startswith(base)
            page.goto(shared);assert page.locator('#search').input_value()=='145.500 MHz'
            assert page.locator('#categories input:checked').count()==1
            page.locator('.entry[href="bands/2m.html"]').click();page.wait_for_url('**/bands/2m.html')
            assert page.locator('.segment-legend').count()==1
            # Handbook navigation: section index and stable heading anchors.
            page.wait_for_selector('.doc-links a[aria-current="page"]')
            assert page.locator('.doc-links a').count()==221
            assert page.locator('.doc-links a[aria-current="page"]').inner_text()=='2 m'
            page.locator('.doc-filter').fill('70 cm')
            assert page.locator('.doc-links li:visible').count()>=1
            page.locator('.doc-filter').fill('')
            assert page.locator('.doc-links li:visible').count()==221
            anchor=page.locator('.doc-heading-links a').first.get_attribute('href')
            assert page.locator(anchor).count()==1
            page.locator('.doc-heading-links a').first.click()
            assert page.evaluate('location.hash')==anchor
            for path,count in [('lora/phy.html',24),('allocations/ro-20khz.html',7),('modes/ft8.html',16),('signals/qpsk.html',18),('tools-rf/cascade.html',27)]:
                assert page.goto(base+path).status==200
                page.wait_for_selector('.doc-links a[aria-current="page"]')
                assert page.locator('.doc-links a').count()==count
                assert page.locator('.doc-heading-links a').count()>=1
            page.set_viewport_size({'width':390,'height':844})
            page.goto(base+'bands/2m.html')
            assert not page.locator('.doc-sidebar details').evaluate('(el)=>el.open')
            assert not page.locator('.doc-toc details').evaluate('(el)=>el.open')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.locator('.doc-sidebar summary').click()
            page.wait_for_selector('.doc-links a[aria-current="page"]')
            page.set_viewport_size({'width':1440,'height':1000})
            page.goto(base+'bands/2m.html')
            page.locator('nav a[href="../search.html"]').click();page.wait_for_url('**/search.html')
            page.locator('#global-query').fill('FT8');page.locator('#global-category').select_option('SDR signals')
            page.reload();assert page.locator('#global-query').input_value()=='FT8';assert page.locator('#global-category').input_value()=='SDR signals'
            assert page.locator('.search-hit[href="signals/ft8.html"]').count()==1
            page.wait_for_function('navigator.serviceWorker.controller !== null',timeout=90000)
            assert page.evaluate('navigator.serviceWorker.controller.scriptURL').endswith('/rf-spectrum-atlas/sw.js')
            assert page.evaluate("(async()=>{const keys=await caches.keys();return keys.some(k=>k.startsWith('rf-atlas:'))})()")
            ctx.set_offline(True)
            page.goto(base+'search.html?'+urlencode({'q':'145.500 MHz'}));assert page.locator('.search-hit[href="bands/2m.html"]').count()==1
            page.locator('.search-hit[href="bands/2m.html"]').click();page.wait_for_url('**/bands/2m.html')
            assert page.locator('.segment-legend').count()==1
            page.wait_for_selector('.doc-links a[aria-current="page"]')
            assert page.locator('.doc-links a').count()==221
            page.goto(base+'calculators.html');assert page.locator('h1').count()==1
            page.goto(base);assert page.locator('.entry').count()==221
            ctx.set_offline(False);assert not errors,errors
            browser.close();print('Real HTTP gate PASS: project subpath, clipboard, restored filters, nested links, search, service worker, offline pages.')
    finally:
        server.shutdown();server.server_close();thread.join()
