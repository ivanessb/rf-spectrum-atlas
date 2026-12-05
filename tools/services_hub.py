"""Generate the service directory and selected international marine channel exports."""
from pathlib import Path
import json,csv
from national import shell,esc
from services import VHF_ROWS,HF_ROWS,NAV_ROWS,GROUPS
ROOT=Path(__file__).resolve().parents[1]

def fmt(n):
 return f'{n/1000000:.6f}'.rstrip('0').rstrip('.')+' MHz' if n>=1000000 else f'{n/1000:g} kHz'
def table(headers,rows,ident):
 return '<div class="table-scroll"><table id="'+ident+'"><thead><tr>'+''.join('<th>'+esc(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+x+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def link(ident,label):return f'<a href="bands/{esc(ident)}.html">{esc(label)}</a>'
def build():
 data=json.loads((ROOT/'assets/data.json').read_text());entries=data['entries'];sources=data['sources'];by={d['id']:d for d in entries}
 rows=[dict(channel=ch,ship_hz=ship,coast_hz=coast,use=use,mode=mode,source='MARVHF',locator='International table, channel '+ch) for ch,ship,coast,use,mode in VHF_ROWS]
 (ROOT/'assets/marine-channels.json').write_text(json.dumps({'scope':'Selected international channel references; not Romanian assignments','vhf':rows,'gmdss':[dict(dsc_hz=dsc,voice_carrier_hz=voice,source='MARHF') for dsc,voice in HF_ROWS],'navtex':[dict(hz=f,role=role,source='NAVTEX') for f,role in NAV_ROWS]},indent=2))
 with (ROOT/'assets/marine-channels.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 with (ROOT/'assets/gmdss-channels.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['dsc_hz','voice_carrier_hz','source']);w.writerows([(*r,'MARHF') for r in HF_ROWS])
 titles={'Aviation':'Aviation & navigation','Maritime':'Maritime communications','Military & government':'Military & government','Emergency & safety':'Emergency & safety'}
 grouphtml=''
 for i,g in enumerate(GROUPS):
  records=[d for d in entries if d['category']==g];cards=''.join(f'<a class="related service-record" data-category="{esc(g)}" data-low="{d["low"]}" data-high="{d["high"]}" href="bands/{esc(d["id"])}.html"><b>{esc(d["title"])}</b><span>{esc(fmt(d["low"]) if d["low"]==d["high"] else fmt(d["low"])+" – "+fmt(d["high"]))}</span><small>{esc(d["status"])}</small></a>' for d in records)
  grouphtml+=f'<section class="panel service-group" id="svc-{i}" style="--cat:{data["categories"][g]}"><h2><span class="service-dot"></span> {esc(titles[g])} <small class="muted">{len(records)} entries</small></h2><div class="related-grid">{cards}</div></section>'
 marine=table(['Channel','Ship carrier','Coast carrier','Use','Mode'],[[link('marine-ch'+ch,ch),esc(fmt(ship)),link('marine-ch'+ch+'-coast',fmt(coast)) if coast is not None and coast!=ship else esc(fmt(coast) if coast is not None else 'Not listed'),esc(use),esc(mode)] for ch,ship,coast,use,mode in VHF_ROWS],'marinegrid')
 hf=table(['DSC centre','Voice carrier (USB)','Scope'],[[link(f'gmdss-dsc-{i}',fmt(dsc)),link(f'gmdss-voice-{i}',fmt(voice)),'International reference'] for i,(dsc,voice) in enumerate(HF_ROWS)],'gmdssgrid')
 body=f'''<div class="eyebrow">PUBLIC SERVICE REFERENCE / AVIATION · MARITIME · SAFETY</div><h1>Radio <span class="accent">services.</span></h1><p class="lead">Explore public communication and navigation standards, selected international channels and regulatory context. Frequency references are not live assignments or permission to transmit.</p><div class="metrics service-metrics"><div><small>Aviation records</small><strong>{sum(d['category']=='Aviation' for d in entries)}</strong></div><div><small>Maritime records</small><strong>{sum(d['category']=='Maritime' for d in entries)}</strong></div><div><small>International VHF channel rows</small><strong>{len(VHF_ROWS)}</strong></div><div><small>MF/HF distress pairs</small><strong>{len(HF_ROWS)}</strong></div></div><div class="ham-jump"><a href="#svc-0">Aviation</a><a href="#svc-1">Maritime</a><a href="#svc-2">Government</a><a href="#svc-3">Emergency</a><a href="#marine-channels">Channel tables</a></div><section class="panel"><h2>Find a service reference</h2><div class="national-controls"><label>Keyword / frequency with unit<input id="svcq" type="search" placeholder="156.8 MHz, VOR, NAVTEX…"></label><label>Category<select id="svccat"><option value="">All service categories</option>{''.join('<option>'+esc(g)+'</option>' for g in GROUPS)}</select></label><button id="svcclear">Reset</button></div><p id="svccount" role="status" class="muted"></p><p class="notice">A matching broad range does not identify a received signal. Safety channels are reserved for authorized purposes; for public emergencies in Romania call 112.</p></section>{grouphtml}<section class="panel" id="marine-channels"><h2>Selected international maritime VHF channel table</h2><p>Ship/coast carrier separation is preserved. These 15 selected channel rows are not the complete RR Appendix 18 or a national channel assignment list. Channels for inland waterways may differ. Never transmit test distress calls.</p>{marine}<p><a href="assets/marine-channels.csv" download>CSV</a> · <a href="assets/marine-channels.json" download>JSON</a> · <a href="{sources['MARVHF'][1]}">Source: international marine channel table</a></p></section><section class="panel"><h2>GMDSS MF/HF reference pairs</h2><p>Voice carrier and DSC centre frequencies are distinct. These are standard references, not an assurance of a coast-station watch.</p>{hf}<p><a href="assets/gmdss-channels.csv" download>CSV</a> · <a href="{sources['MARHF'][1]}">Source: GMDSS table</a></p></section><section class="panel"><h2>Channel designators vs. carriers</h2><p>In European aviation, an 8.33 kHz channel label is not always its carrier. For example, 118.005 is the channel designator for an 8.33 kHz channel at a 118.000 MHz carrier. Do not treat the number displayed as a measured RF carrier. This site does not provide operational ATC assignments.</p><p><a href="{sources['AIR833'][1]}">EUROCONTROL 8.33 kHz implementation support</a></p><h2>Governmental and emergency context</h2><p>Governmental use does not mean military use. Public harmonisation ranges do not identify operational channels, network identities or deployed infrastructure. No such assignments are collected. <a href="national.html">National table (partial)</a> · <a href="{sources['EU112'][1]}">112 emergency number</a>.</p></section>'''
 (ROOT/'services.html').write_text(shell('Radio services',body).replace('</body>','<script defer src="assets/services.js"></script></body>'))
 for p in ROOT.rglob('*.html'):
  s=p.read_text();pre='./' if p.parent==ROOT else '../'
  for file,label in [('amateur.html','Amateur'),('services.html','Services')]:
   item=f'<a href="{pre}{file}">{label}</a>'
   if item not in s:s=s.replace('<nav>','<nav>'+item,1)
  s=s.replace('v0.4','v0.5').replace('v0.3','v0.5');p.write_text(s)
 print('Service directory:',sum(d['category'] in GROUPS for d in entries),'entries;',len(rows),'VHF rows;',len(HF_ROWS),'GMDSS pairs')
if __name__=='__main__':build()
