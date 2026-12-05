"""Generate RF calculator catalogue and individual offline calculator pages."""
from pathlib import Path
from html import escape as esc
from national import shell as base_shell
from rf_tools_data import TOOLS,SOURCES
ROOT=Path(__file__).resolve().parents[1]

def shell(title,body,sub=False):
    p='../' if sub else './'
    nav=''.join(f'<a href="{p}{path}">{label}</a>' for path,label in [('lora.html','LoRa &amp; mesh'),('services.html','Services'),('amateur.html','Amateur')])
    return base_shell(title,body,sub).replace('<nav>','<nav>'+nav,1).replace('RF Spectrum Atlas · v0.3','RF Spectrum Atlas · v0.7')

def calculator(tool):
    ident,group,title,fields,outputs,formula,scope,source=tool
    fields_html=''.join(f'<label>{esc(label)}<input type="number" step="any" value="{default}" data-default="{default}"></label>' for label,default in fields)
    results=''.join(f'<div><small>{esc(label)}</small><strong data-output="{key}">—</strong><span>{esc(unit)}</span></div>' for key,label,unit in outputs)
    source_html='' if not source else f'<p class="muted">Reference: <a href="{esc(SOURCES[source][1])}">{esc(SOURCES[source][0])}</a></p>'
    return f'<section class="panel calc rf-card" id="{ident}" data-calc="{ident}" data-group="{esc(group)}"><div class="eyebrow">{esc(group)}</div><h2>{esc(title)}</h2><div class="rf-fields">{fields_html}</div><div class="rf-results" aria-live="polite">{results}</div><p class="rf-error" role="alert" hidden></p><div class="rf-actions"><button type="button" class="rf-reset">Reset inputs</button><button type="button" class="rf-copy">Copy results</button><span class="rf-status" role="status"></span></div><div class="rf-formula"><b>Model</b><p>{esc(formula)}</p></div><p class="notice">{esc(scope)}</p>{source_html}</section>'

def main():
    dest=ROOT/'tools-rf';dest.mkdir(exist_ok=True)
    groups=list(dict.fromkeys(t[1] for t in TOOLS));assert len({t[0] for t in TOOLS})==len(TOOLS)
    for t in TOOLS:
        ident,group,title,*_=t
        body=f'<a class="back" href="../calculators.html">← RF Engineering Toolbox</a><h1>{esc(title)}</h1><p class="lead">Interactive engineering model · {esc(group)}</p>'+calculator(t)+'<script defer src="../assets/rf-math.js"></script><script defer src="../assets/calculators.js"></script>'
        (dest/f'{ident}.html').write_text(shell(title,body,True),encoding='utf-8')
    options=''.join(f'<option>{esc(g)}</option>' for g in groups)
    jumps=''.join(f'<a href="#{t[0]}">{esc(t[2])}</a>' for t in TOOLS)
    grouped=''.join(f'<section class="rf-group" data-group="{esc(g)}"><h2>{esc(g)}</h2><div class="calc-grid">'+''.join(calculator(t).replace('</section>',f'<p><a href="tools-rf/{t[0]}.html">Open standalone calculator →</a></p></section>') for t in TOOLS if t[1]==g)+'</div></section>' for g in groups)
    sources=''.join(f'<li><a href="{esc(url)}">{esc(label)}</a></li>' for label,url in SOURCES.values())
    body=f'''<div class="eyebrow">ENGINEERING TOOLS / v0.7</div><h1>RF Engineering Toolbox</h1><p class="lead">{len(TOOLS)} interactive calculators, from RF power and propagation to receiver noise and impedance matching. All calculations run locally in your browser.</p><div class="metrics"><div><small>Interactive models</small><strong>{len(TOOLS)}</strong></div><div><small>Engineering categories</small><strong>{len(groups)}</strong></div><div><small>Offline operation</small><strong>100%</strong></div></div><section class="panel rf-toolbar"><label>Find a calculator<input id="rf-search" type="search" placeholder="VSWR, noise, Fresnel, dBm…"></label><label>Category<select id="rf-group"><option value="">All categories</option>{options}</select></label><p id="rf-count" role="status">{len(TOOLS)} calculators</p><p><a href="lora.html#lora-lab">Open the dedicated SX126x LoRa airtime lab →</a></p><details><summary>Jump to a calculator</summary><div class="ham-jump">{jumps}</div></details></section>{grouped}<section class="panel"><h2>References and methodology</h2><p>Models are ideal engineering estimates, not a radio coverage prediction, regulatory authorization, component selection guarantee or RF measurement. Source links are technical references, not certifications of this implementation. Values are calculated in double precision; displayed results are rounded.</p><ul>{sources}</ul></section><script defer src="assets/rf-math.js"></script><script defer src="assets/calculators.js"></script>'''
    (ROOT/'calculators.html').write_text(shell('RF Engineering Toolbox',body),encoding='utf-8')
    for page in ROOT.rglob('*.html'):
        text=page.read_text(encoding='utf-8');updated=text.replace('v0.6 ·','v0.7 ·').replace('RF Spectrum Atlas · v0.3','RF Spectrum Atlas · v0.7')
        if page.name=='sources.html' and 'Engineering calculator references</h2>' not in updated:
            updated=updated.replace('</main>',f'<section class="panel"><h2>Engineering calculator references</h2><p>These supplementary references support the mathematical models in the <a href="calculators.html">RF Engineering Toolbox</a>.</p><ul>{sources}</ul></section></main>')
        if updated!=text:page.write_text(updated,encoding='utf-8')
    print(f'Generated {len(TOOLS)} RF models, standalone pages and {len(groups)} categories.')
if __name__=='__main__':main()
