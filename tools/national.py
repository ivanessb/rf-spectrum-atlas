"""Build a separate, provenance-aware national allocation layer. No inferred rows."""
from pathlib import Path
import csv, json, html, re
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
MIN,MAX=20_000,100_000_000_000
FIELDS=['id','low_hz','high_hz','kind','primary','secondary','use','applications','source','locator','effective','review']
USES={'G','NG','G/NG','G(A)/NG','G(A)','Unknown'}
REVIEWS={'text-only','legal-text-mirror','official-summary','visual-reviewed'}
def load(path,sources):
    with open(path,encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=FIELDS:raise ValueError('Invalid CSV header')
        rows=list(reader)
    ids=set()
    for r in rows:
        if None in r or any(v is None for v in r.values()):raise ValueError('Malformed CSV row')
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*',r['id']) or r['id'] in ids:raise ValueError('Duplicate or invalid ID')
        ids.add(r['id'])
        for k in ('low_hz','high_hz'):
            if not re.fullmatch(r'[0-9]+',r[k]):raise ValueError('Frequency must be integer Hz')
            r[k]=int(r[k])
        if not 0<r['low_hz']<r['high_hz']<=3_000_000_000_000 or r['high_hz']<=MIN or r['low_hz']>=MAX:raise ValueError('Range invalid or outside atlas')
        if r['kind'] not in {'allocation','application'} or r['use'] not in USES or r['review'] not in REVIEWS:raise ValueError('Invalid classification')
        if r['source'] not in sources or not r['locator'].strip():raise ValueError('Missing provenance')
        if r['kind']=='allocation' and not (r['primary'] or r['secondary']):raise ValueError('Missing allocation services; use explicit Unallocated if applicable')
        if r['kind']=='application' and (not r['applications'] or r['primary'] or r['secondary']):raise ValueError('Application cannot assert allocation priority')
        if r['effective']:date.fromisoformat(r['effective'])
    alloc=sorted((r for r in rows if r['kind']=='allocation'),key=lambda r:r['low_hz'])
    for a,b in zip(alloc,alloc[1:]):
        if a['high_hz']>b['low_hz']:raise ValueError('Overlapping national allocation rows: replace superseded rows before import')
    return sorted(rows,key=lambda r:(r['low_hz'],r['high_hz'],r['id']))
def gaps(rows):
    cursor=MIN; out=[]
    for r in rows:
        if r['kind']!='allocation':continue
        a,b=max(MIN,r['low_hz']),min(MAX,r['high_hz'])
        if a>cursor:out.append([cursor,a])
        cursor=max(cursor,b)
    if cursor<MAX:out.append([cursor,MAX])
    return out

def esc(s):return html.escape(str(s),quote=True)
def fmt(n):
    for u,k in [('GHz',10**9),('MHz',10**6),('kHz',1000),('Hz',1)]:
        if n>=k:return f'{n/k:.9f}'.rstrip('0').rstrip('.')+' '+u
    return '0 Hz'
def shell(title,body,sub=False,script=False):
    p='../' if sub else './'
    scripts=f'<script defer src="{p}assets/national-data.js"></script><script defer src="{p}assets/national.js"></script>' if script else ''
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} | RF Spectrum Atlas</title><link rel="stylesheet" href="{p}assets/style.css"><script defer src="{p}assets/theme.js"></script>{scripts}</head><body><header class="top"><a class="brand" href="{p}index.html"><span class="mark">▥</span><span>RF<span class="accent"> ATLAS</span><small>SPECTRUM FIELD GUIDE</small></span></a><nav><a href="{p}index.html">Explorer</a><a href="{p}national.html">National table</a><a href="{p}calculators.html">RF tools</a><a href="{p}sources.html">Sources</a><button id="theme" aria-label="Toggle color theme">◐</button></nav></header><main>{body}</main><footer><span>RF Spectrum Atlas · v0.3</span><span>Partial research dataset · Not transmission authorization</span></footer></body></html>'
def build():
    sources=json.loads((ROOT/'data/national_sources.json').read_text());rows=load(ROOT/'data/national.csv',sources)
    data={'rows':rows,'sources':sources,'gaps':gaps(rows),'scope':[MIN,MAX],'review_date':'2026-12-05','complete':False}
    (ROOT/'assets/national-data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    (ROOT/'assets/national-data.js').write_text('window.NATIONAL='+json.dumps(data,ensure_ascii=False)+';\n')
    old=json.loads((ROOT/'assets/data.json').read_text())['entries']
    out=ROOT/'allocations';out.mkdir(exist_ok=True)
    for r in rows:
        title=fmt(r['low_hz'])+' – '+fmt(r['high_hz']);s=sources[r['source']]
        overlap=[d for d in old if d['category']!='Spectrum overview' and d['low']<r['high_hz'] and d['high']>=r['low_hz']]
        links=''.join(f'<a class="related" href="../bands/{esc(d["id"])}.html"><b>{esc(d["title"])}</b><span>{esc(d["status"])}</span></a>' for d in overlap)
        body=f'<a href="../national.html">← National table</a><section class="detail-hero" style="--cat:var(--accent)"><div class="eyebrow">ROMANIA / {esc(r["kind"])}</div><h1>{esc(title)}</h1><p>{esc(r["review"])}</p></section><section class="panel"><h2>Allocation and use</h2><table>'+''.join(f'<tr><th>{esc(k)}</th><td>{esc(v or "Not established by this record")}</td></tr>' for k,v in [('Record type',r['kind']),('Primary services',r['primary']),('Secondary services',r['secondary']),('National use status',r['use']),('Selected applications (not exhaustive)',r['applications']),('Effective date',r['effective'])])+'</table><p class="notice">A government use status does not establish a military assignment. A service allocation is not a licence.</p></section>'
        body+=f'<section class="panel"><h2>Evidence</h2><p><a href="{esc(s["url"])}">{esc(s["title"])}</a> · {esc(r["locator"])}</p><p>{esc(s["note"])}</p>'+(f'<p><a href="{esc(s["mirror"])}">Text mirror used for transcription</a></p>' if 'mirror' in s else '')+'</section>'
        body+='<section class="panel"><h2>Overlapping technical catalogue</h2><p>These are context links, not evidence of national authorization.</p><div class="related-grid">'+(links or '<p>No matching curated entry yet.</p>')+'</div></section>'
        (out/(r['id']+'.html')).write_text(shell(title,body,True))
    body='''<div class="eyebrow">REGULATORY LAYER / ROMANIA</div><h1>National <span class="accent">allocation table.</span></h1><p class="lead">Browse sourced TNABF excerpts independently from operating recommendations, protocols and actual assignments.</p><div class="national-warning"><b>PARTIAL DATASET · full annex import blocked</b><p>Only accessible excerpts are included. Uncovered intervals are unknown, not unallocated. Full-page visual verification and footnote audit remain pending.</p></div><div class="metrics"><div><small>Allocation rows</small><strong id="nalloc">—</strong></div><div><small>Application references</small><strong id="napp">—</strong></div><div><small>Unreviewed gaps</small><strong id="ngaps">—</strong></div></div><section class="panel"><div class="toolbar"><h2>Coverage map</h2><span class="tag">Logarithmic · 20 kHz–100 GHz</span></div><div id="nplot" class="plotbox"></div><p class="muted">Teal: imported allocation intervals. Grey: not imported. Application references do not count as allocation coverage.</p></section><section class="panel"><h2>Search and filter</h2><div class="national-controls"><label>Frequency / keyword<input id="nsearch" placeholder="3.65 GHz, Fixed, RLAN…" type="search"></label><label>Record type<select id="nkind"><option value="">All records</option><option value="allocation">Allocation</option><option value="application">Application</option></select></label><label>National use<select id="nuse"><option value="">All statuses</option><option>G</option><option>NG</option><option>G/NG</option><option>G(A)/NG</option><option>G(A)</option><option>Unknown</option></select></label><label>Service priority<select id="npriority"><option value="">All priorities</option><option value="primary">Primary services</option><option value="secondary">Secondary services</option></select></label><button id="nclear">Reset</button></div><p id="nstatus" role="status" class="notice"></p><div class="table-scroll"><table><thead><tr><th>Frequency range</th><th>Record</th><th>Primary</th><th>Secondary</th><th>Use</th><th>Applications</th><th>Evidence</th></tr></thead><tbody id="nrows"></tbody></table></div><p><a href="assets/national-data.json" download>Download JSON</a> · <a href="data/national.csv" download>Download CSV</a></p></section><section class="panel"><h2>Unknown intervals</h2><p>Allocation rows use half-open ranges [lower, upper) for lookup. Original source boundaries are preserved; coverage is clipped to the atlas scope.</p><div id="gaplist"></div></section><section class="panel"><h2>How to read this table</h2><p>Primary / secondary describe allocation priority, not licence class. G = governmental, NG = non-governmental, G/NG = shared. Special statuses require original TNABF notes. Unknown means the accessible evidence did not establish the value. No operational assignments are included.</p><p><a href="https://www.ancom.ro/reglementare-ro/spectru-radio-ro/tnabf-3/">Official ANCOM register</a> · <a href="https://efis.cept.org/">CEPT EFIS</a></p></section><noscript>JavaScript required for filters. The CSV and JSON files remain available.</noscript>'''
    (ROOT/'national.html').write_text(shell('National table',body,script=True))
    print(f'National layer: {len(rows)} rows; {len(data["gaps"])} gaps; NOT complete.')
if __name__=='__main__':build()
