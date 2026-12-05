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
            # Shared identity, keyboard scroll regions, and mobile filter disclosure.
            assert page.locator('.brand-name').inner_text()=='RF Spectrum Atlas'
            page.wait_for_function("document.querySelector('.brand-symbol')?.complete && document.querySelector('.brand-symbol').naturalWidth>0")
            assert page.locator('link[rel=icon][type="image/svg+xml"]').count()==1
            assert page.locator('#entries').get_attribute('tabindex')=='0'
            assert page.locator('#plot').get_attribute('role')=='region'
            page.set_viewport_size({'width':390,'height':844})
            page.wait_for_function("document.querySelector('.filter-toggle').getAttribute('aria-expanded')==='false'")
            page.locator('.filter-toggle').click()
            assert page.locator('#categories').is_visible()
            page.locator('.filter-toggle').click()
            assert not page.locator('#categories').is_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.set_viewport_size({'width':1440,'height':1000})
            page.wait_for_function("!document.getElementById('service-filter-body').hidden")
            # Spectrum viewport: lossless overlap lanes, linear and logarithmic zoom, pan and drag.
            assert page.locator('#plot a').count()==221
            assert page.locator('.spectrum-body').get_attribute('aria-label').startswith('Logarithmic')
            page.locator('#start').fill('430 MHz');page.locator('#end').fill('440 MHz');page.locator('#apply').click()
            assert page.locator('.spectrum-body').get_attribute('aria-label').startswith('Linear')
            assert page.locator('#plot a').count()==page.locator('.entry').count()==22
            assert page.evaluate("""()=>{const lanes=new Map();for(const e of document.querySelectorAll('.spectrum-band')){const y=e.y.baseVal.value,x=e.x.baseVal.value,w=e.width.baseVal.value;if(!lanes.has(y))lanes.set(y,[]);lanes.get(y).push([x,x+w]);}return [...lanes.values()].every(row=>row.sort((a,b)=>a[0]-b[0]).every((v,i)=>!i||v[0]>=row[i-1][1]));}""")
            page.locator('#zoomIn').click();assert page.locator('#start').input_value()=='432.5 MHz';assert page.locator('#end').input_value()=='437.5 MHz'
            page.locator('#panRight').click();assert page.locator('#start').input_value()=='433.75 MHz';assert page.locator('#end').input_value()=='438.75 MHz'
            page.locator('#axisScale').select_option('log');assert page.locator('.spectrum-body').get_attribute('aria-label').startswith('Logarithmic')
            page.locator('#axisScale').select_option('linear');page.locator('#start').fill('430 MHz');page.locator('#end').fill('440 MHz');page.locator('#apply').click()
            page.locator('#plot').scroll_into_view_if_needed()
            def point(f):
                return page.locator('.spectrum-body').evaluate("(el,f)=>{const p=el.createSVGPoint();p.x=190+810*f;p.y=42;const q=p.matrixTransform(el.getScreenCTM());return [q.x,q.y]}",f)
            a,b=point(.2),point(.8);page.mouse.move(*a);page.mouse.down();page.mouse.move(*b,steps=6);page.mouse.up()
            def assert_mhz(lo,hi):
                # Pointer coordinates are limited by browser/device pixel precision.
                def mhz(id): return float(page.locator('#'+id).input_value().split()[0])
                assert abs(mhz('start')-lo)<.025 and abs(mhz('end')-hi)<.025
            assert_mhz(432,438)
            page.locator('#dragMode').select_option('pan');page.locator('#plot').scroll_into_view_if_needed()
            a,b=point(.5),point(.25);page.mouse.move(*a);page.mouse.down();page.mouse.move(*b,steps=6);page.mouse.up()
            assert_mhz(433.5,439.5)
            page.locator('#dragMode').select_option('select');page.locator('#plot').scroll_into_view_if_needed()
            previous=page.locator('#rangeLabel').inner_text()
            a=point(.25);page.mouse.move(*a);page.keyboard.down('Shift');page.mouse.wheel(0,-120);page.wait_for_function("old=>document.getElementById('rangeLabel').textContent!==old",arg=previous);page.keyboard.up('Shift')
            assert_mhz(434,438)
            page.locator('#start').fill('20 kHz');page.locator('#end').fill('21 kHz');page.locator('#apply').click();page.locator('#panLeft').click()
            assert page.locator('#rangeLabel').inner_text()=='20 kHz — 21 kHz'
            page.locator('#start').fill('99 GHz');page.locator('#end').fill('100 GHz');page.locator('#apply').click();page.locator('#panRight').click()
            assert page.locator('#rangeLabel').inner_text()=='99 GHz — 100 GHz'
            page.locator('#axisScale').select_option('auto');page.locator('#reset').click()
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
            assert page.locator('.top nav a[aria-current="location"]').get_attribute('href')=='../index.html'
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
            # Live RF workbench: schematic values follow inputs and reset.
            page.goto(base+'tools-rf/cascade.html')
            assert page.locator('.rf-bench').count()==1
            assert 'Total gain 32 dB' in page.locator('.rf-schematic').inner_text()
            page.locator('.rf-fields input').first.fill('20')
            assert page.locator('[data-output="gain"]').inner_text()=='37'
            assert 'Total gain 37 dB' in page.locator('.rf-schematic').inner_text()
            page.locator('.rf-fields input').first.fill('')
            assert page.locator('.rf-error').is_visible()
            assert page.locator('.rf-schematic svg text').count()==0
            page.locator('.rf-reset').click()
            assert 'Total gain 32 dB' in page.locator('.rf-schematic').inner_text()
            page.goto(base+'tools-rf/lmatch.html')
            assert 'higher resistance side' in page.locator('.rf-schematic').inner_text()
            page.locator('.rf-fields input').nth(1).fill('300')
            assert 'Source 300 Ω' in page.locator('.rf-schematic').inner_text()
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            # SDR workbench: FFT marker follows bin index, pointer and FFT changes.
            page.goto(base+'sdr.html')
            assert page.locator('.sdr-workbench').count()==1
            page.locator('#sdr-mode').select_option('css')
            slider=page.locator('.sdr-marker input')
            assert slider.input_value()=='64'
            assert 'Marker 0 Hz' in page.locator('.sdr-marker-readout').inner_text()
            slider.focus();slider.press('Home')
            assert 'Marker -125 kHz' in page.locator('.sdr-marker-readout').inner_text()
            slider.press('End')
            assert 'Marker 123.05 kHz' in page.locator('.sdr-marker-readout').inner_text()
            c=page.locator('#sdr-spectrum');c.scroll_into_view_if_needed();box=c.bounding_box()
            c.click(position={'x':box['width']*(58+724*.5)/800,'y':box['height']*.4})
            assert 'Marker 0 Hz' in page.locator('.sdr-marker-readout').inner_text()
            page.locator('#sdr-fft').select_option('256')
            assert slider.input_value()=='128'
            assert 'Marker 0 Hz' in page.locator('.sdr-marker-readout').inner_text()
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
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
            page.goto(base+'signals/qpsk.html');assert page.locator('.sdr-workbench').count()==1
            assert 'generated' in page.locator('#sdr-status').inner_text()
            page.goto(base+'calculators.html');assert page.locator('h1').count()==1
            page.goto(base);assert page.locator('.entry').count()==221
            ctx.set_offline(False);assert not errors,errors
            browser.close();print('Real HTTP gate PASS: project subpath, clipboard, restored filters, nested links, search, service worker, offline pages.')
    finally:
        server.shutdown();server.server_close();thread.join()
