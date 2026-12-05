"""Amateur reference layer: historical national authorization table and regional plan summaries."""
from decimal import Decimal
from pathlib import Path
import json,csv,html
ROOT=Path(__file__).resolve().parents[1]
LAW='https://www.ancom.ro/decizie/decizia-preedintelui-ancom-nr-139-2022-privind-modificarea-i-completarea-deciziei-preedintelui-autoritii-naionale-pentru-administrare-i-reglementare-in-comun/'
MIRROR='https://infodosar.ro/monitorul-oficial/autoritatea-nationala-pentru-administrare-si-reglementare-in-comunicatii/35947-decizie-139-2022'
HANDBOOK='https://www.iaru-r1.org/wp-content/uploads/2026/02/VHF_Handbook_V10_03_final.pdf'
CALLBOOK='https://www.ancom.ro/category/autorizare-ro/radioamatori/'
# Row numbers follow Decision 139/2022, article I(10). Frequencies in MHz.
RAW='''2200m .1357 .1378 S GA/N 1
630m .472 .479 S GA/N 1
160m 1.81 1.83 P GA/G/N H
160m 1.83 1.85 P N H
160m 1.85 2 S GA/N H
80m 3.5 3.8 P GA/G/N H
60m 5.3515 5.3665 S GA/G/N H0
40m 7 7.1 P N H
40m 7.1 7.2 P N H
30m 10.1 10.15 S GA/N H
20m 14 14.25 P N H
20m 14.25 14.35 P N H
17m 18.068 18.168 P N H
15m 21 21.45 P N H
12m 24.89 24.99 P N H
10m 28 29.7 P N H
6m 50 52 S GA/N H0
4m 70 70.3 S GA/N 20
2m 144 146 P N H
70cm 431.2 432 P N U
70cm 432 433.05 P N U
70cm 433.05 434.79 P N U
70cm 434.79 438 P GA/N U
70cm 438 440 P N U
23cm 1240 1300 S GA/N U
13cm 2300 2335 S N U
13cm 2335 2400 S GA/N U
13cm 2400 2450 S GA/N U
5cm 5650 5850 S GA/N U
3cm 10000 10150 S GA/N U
3cm 10150 10300 S N U
3cm 10300 10400 S GA/N U
3cm 10400 10450 S GA/N U
3cm 10450 10500 S GA/N U
12cm 24000 24050 P N U
12cm 24050 24250 S GA/N U
6mm 47000 47200 P N U
4mm 75500 76000 S N U
4mm 76000 77500 S N U
4mm 77500 78000 P N U
4mm 78000 79000 S GA/N U
4mm 79000 81000 S GA/N U
4mm 81000 81500 S G/GA/N U'''
def hz(v):return int(Decimal(str(v))*1000000)
def mhz(n):return f'{n/1000000:.6f}'.rstrip('0').rstrip('.')
def legal_rows():
 out=[]
 for i,line in enumerate(RAW.splitlines(),1):
  band,a,b,priority,use,p=line.split(); power={'1':[1]*4,'20':[20]*4,'H':[400,200,100,50],'H0':[400,200,100,50],'U':[200,100,50,30]}[p]
  note=[]
  if i in (7,18):note.append('Individual authorization for this band required.')
  if p=='H' or i==21:note.append('Conditional Class I increase up to 1000 W; section III and applicable procedure, not automatic.' if i not in (19,21) else 'Conditional Class I increase up to 1000 W only in '+('144–144.4 MHz' if i==19 else '432–432.3 MHz')+'; section III applies.')
  if 'G' in use:note.append('Shared status: notification or favourable approval of competent authorities under Annex II(5–6), as applicable.')
  if i==25:note.append('Additional RNSS/Galileo protection restrictions apply; current permitted limits not established here.')
  out.append(dict(row=i,band=band,low=hz(a),high=hz(b),priority={'P':'Primary','S':'Secondary'}[priority],use='/'.join({'GA':'G(A)','N':'NG','G':'G'}[x] for x in use.split('/')),power=power,metric='ERP' if p=='1' else 'PEP',note=' '.join(note) or 'Subject to licence and applicable interfaces.',source='ANCOM139',locator=f'Article I(10), annex II(1), row {i}'))
 return out
# Selected regional recommendations, not legal allocations. Source handbook sections 7.5–7.13.
PLANS={
'70cm':(41,'431.2 431.975 — National coordination / repeater input options|432 432.4 2700 Narrowband CW / SSB / MGM|432.4 432.49 500 Beacons|432.491 432.493 500 Experimental beacons|432.5 432.975 — Digital / repeater coordination|433 433.375 — FM / digital voice repeater inputs|433.4 433.5875 — FM / digital voice simplex|434 434.5875 — All modes / coordinated digital|434.6 434.9875 — Repeater outputs|435 436 — Satellite|436 438 — Satellite / conditional DATV and data|438 440 — All modes / coordinated repeaters and data'),
'23cm':(45,'1240 1240.5 2700 Reserved narrowband|1240.5 1240.75 500 Reserved beacons|1240.75 1241 20000 Reserved FM/DV|1241 1243.25 20000 All modes / repeater outputs|1243.25 1260 — ATV/DATV|1260 1270 — Satellite|1270 1272 20000 All modes / repeater inputs|1272 1290.994 — ATV/DATV|1290.994 1291.481 20000 FM/DV repeater inputs|1291.494 1296 — All modes|1296 1296.15 500 CW / MGM / EME|1296.15 1296.8 2700 CW / SSB / MGM|1296.8 1296.994 500 Beacons|1296.994 1297.481 20000 FM/DV repeater outputs|1297.494 1297.981 20000 FM/DV simplex|1298 1299 20000 Mixed use|1299 1299.75 150000 Digital data|1299.75 1300 20000 All modes'),
'13cm':(48,'2300 2320 20000 Subregional coordination|2320 2320.8 — All modes / weak signals|2320.8 2321 — Beacons|2321 2322 20000 FM/DV simplex and repeaters|2322 2355 — ATV|2355 2365 — Digital data|2365 2370 — Repeaters|2370 2392 — ATV|2392 2400 — Digital data|2400 2450 — Satellite / conditional alternatives'),
'5cm':(50,'5650 5670 — Satellite uplink|5670 5700 — MGM|5700 5760 — All modes|5760 5760.8 2700 Narrowband|5760.8 5760.99 — Beacons|5761 5762 — All modes|5762 5830 — All modes|5830 5850 — Satellite downlink'),
'3cm':(51,'10000 10150 — MGM|10150 10250 — All modes|10250 10350 — MGM|10350 10368 — All modes|10368 10368.8 2700 Narrowband|10368.8 10368.99 — Beacons|10369 10450 — All modes|10450 10500 — Satellite / alternative narrowband'),
'12cm':(52,'24000 24048 — All modes|24048 24048.8 2700 Narrowband / satellite|24048.8 24048.995 — Beacons|24049 24050 2700 Narrowband / satellite|24050 24250 — All modes'),
'6mm':(53,'47000 47088 — All modes|47088 47090 2700 Narrowband / satellite|47090 47200 — All modes'),
'4mm':(54,'75500 76000 2700 Narrowband / satellite|76000 77500 — All modes|77500 77501 2700 Narrowband / satellite|77501 78000 — All modes (preferred)|78000 81500 — All modes (not preferred)')}
# Pairs are possible grid centres, not an inventory of operational repeaters.
def channels():
 result=[]
 for band,profile,start,end,step,offset in [('10m','100 kHz',29620000,29690000,10000,-100000),('2m','600 kHz',145600000,145787500,12500,-600000),('70cm','7.6 MHz (RO-clipped)',438800000,439587500,12500,-7600000),('70cm','1.6 MHz',434600000,434975000,12500,-1600000),('70cm','2 MHz (selected 25 kHz raster)',434600000,434975000,25000,-2000000),('23cm','6 MHz',1297000000,1297475000,25000,-6000000),('23cm','28 MHz',1242025000,1242700000,25000,28000000)]:
  for rx in range(start,end+1,step):
   tx=rx+offset
   # 438.8 centre yields exactly 431.2 MHz, insufficient edge clearance.
   if band=='70cm' and tx<=431200000:continue
   name=f'RV{(rx-145000000)//12500:02d}' if band=='2m' else f'RU{(rx-430000000)//12500:03d}' if band=='70cm' else ('RM'+str((rx-1297000000)//25000) if profile=='6 MHz' else 'RS'+str((rx-1242025000)//25000+1) if profile=='28 MHz' else str((rx-start)//step+1))
   result.append(dict(band=band,profile=profile,channel=name,rx=rx,tx=tx,offset=offset,step=step,source='HF2020' if band=='10m' else 'VHF2026'))
 return result

def expand_amateur(D,S,add,hz):
 S.update(ANCOM139=('ANCOM Decision 139/2022 · official decision register',LAW),ANCOM139TEXT=('Decision 139/2022 · legal text mirror',MIRROR),VHF2026=('IARU Region 1 VHF Handbook v10.03 (February 2026)',HANDBOOK),CALLBOOK=('ANCOM amateur radio register / repeater callbook',CALLBOOK),WSJTX=('WSJT-X user guide', 'https://wsjtx.github.io/wsjtx/guide-full.html'))
 by={d['id']:d for d in D}
 add('9cm','9 cm – regional plan only',3400,3475,'Amateur radio','IARU regional microwave plan; no corresponding row in the Romanian 2022 amateur table.','VHF2026 ANCOM139',scope='ITU Region 1 / not established in Romania',status='Regional recommendation only',mode='CW, SSB, MGM, data',details='No Romanian transmission permission is established. IARU 2026 section 7.8: 3400.1 MHz activity centre, 3400.8–3400.995 MHz beacon segment, 3402–3410 MHz satellite context. National rules override the plan.')
 D[-1]['source_locator']='IARU VHF Handbook 10.03, p. 49; absent in Decision 139/2022 table.'
 for band in set(r['band'] for r in legal_rows()):
  d=by[band]; rows=[r for r in legal_rows() if r['band']==band];d['sources']+=['ANCOM139','ANCOM139TEXT','CALLBOOK'];d['legal_rows']=rows
  d['table'].insert(0,dict(title='Romanian authorization table · 2022 reference (not a current licence check)',columns=['Range (MHz)','Priority','Use','I (W)','II (W)','III (W)','IV (W)','Metric','Conditions'],rows=[[mhz(r['low'])+'–'+mhz(r['high']),r['priority'],r['use'],*r['power'],r['metric'],r['note']] for r in rows]))
  d['details']=d['description']+' '+('The 60 m band requires individual authorization. ' if band=='60m' else '')+'The table below reproduces base limits from the 2022 amendment. It is not a determination of current permitted power; check the current TNABF, radio interfaces and individual authorization. Secondary services must protect primary services. See the amateur hub for conditions.'
  d['source_locator']+='; ANCOM Decision 139/2022 Art. I(10–13), rows '+', '.join(str(r['row']) for r in rows)
  # Practical engineering notes, independent of regulatory permission.
  f=(d['low']+d['high'])/2; lam=299792458/f
  if f<1e6: antenna='Loaded vertical or tuned loop with a low-loss matching network; practical antennas are electrically short.'; prop='Ground wave and, especially at night, skywave. Noise and antenna efficiency often dominate.'
  elif f<30e6: antenna='Resonant dipole, inverted-V or vertical with suitable counterpoise; match feed line and use a choke where needed.'; prop='Ionospheric skywave; usable distance varies with season, time of day, solar flux and antenna elevation pattern.'
  elif f<300e6: antenna='Vertical for FM; horizontally polarized Yagi or dipole for weak-signal SSB/CW.'; prop='Usually line of sight; sporadic-E, tropospheric enhancement or meteor scatter may extend paths depending on band.'
  elif f<3e9: antenna='Vertical for local FM/data; directional Yagi, panel or dish for weak signals and microwave links.'; prop='Line of sight, diffraction and tropospheric enhancement; feeder loss and Fresnel clearance become important.'
  else: antenna='Directional horn, dish or array; use short low-loss waveguide/feed and stable frequency reference.'; prop='Predominantly line of sight, with possible rain scatter or EME; atmospheric attenuation and pointing loss increase in importance.'
  d['table'].append(dict(title='Practical RF engineering',columns=['Parameter','Reference'],rows=[['Free-space half wavelength',f'{lam/2:.4g} m'],['Free-space quarter wavelength',f'{lam/4:.4g} m'],['Antenna options',antenna],['Propagation',prop],['Design note','Dimensions are theoretical; tune the installed antenna. No fixed communication range is guaranteed.']]))
  if band in ('2m','4m'):
   d['sources'].append('VHF2026');d['source_locator']+= '; IARU 2026 pp. '+('38–39' if band=='2m' else '37')
   if band=='4m':
    t=next(t for t in d['table'] if t['title'].startswith('Regional operating'));d['segments']=[dict(low=hz(r[0].split('–')[0]),high=hz(r[0].split('–')[1]),mode=r[1],bandwidth=r[2]) for r in t['rows']]
    d['details']+=' The regional 70.450 MHz FM calling channel lies outside the Romanian 2022 range; 70.260 MHz AM/FM activity is within it, subject to authorization.'
  if band=='23cm':d['details']+=' Do not rely on the 2022 PEP values for operation: current RNSS protection restrictions need separate verification.'
  if band in PLANS:
   page,raw=PLANS[band];d['sources'].append('VHF2026');seg=[]
   for token in raw.split('|'):
    a,b,bw,m=token.split(' ',3);seg.append(dict(low=hz(a),high=hz(b),mode=m,bandwidth=bw))
   d['segments']=seg;d['table']=[t for t in d['table'] if not t['title'].startswith('Regional operating')];d['table'].append(dict(title=f'IARU 2026 regional operating summary · p. {page}',columns=['Range (MHz)','Recommended BW (Hz)','Use'],rows=[[mhz(s['low'])+'–'+mhz(s['high']),s['bandwidth'],s['mode']] for s in seg]));d['source_locator']+=f'; IARU Handbook 10.03 p. {page}'
   d['details']+=' Gaps are omitted, not free spectrum. A dash means no numeric limit reproduced here. Consult all handbook notes.'
  if band=='70cm':
   d['details']+=' IARU 2026 p. 42 has an internally inconsistent boundary for the LoRa/data segment; note (p), p. 44, specifies a 125 kHz maximum for experimental data such as LoRa in indicated segments. No exact LoRa interval is inferred. Analogue ATV is no longer recommended in 70 cm; 436–438 MHz experimental data/DATV is conditional and satellites have priority.'
  pairs=[r for r in channels() if r['band']==band]
  if pairs:
   d['table']=[t for t in d['table'] if 'repeater pairs' not in t['title'] and 'repeater channel pairs' not in t['title']];d['table'].append(dict(title='Selected coordinated repeater grids · not live stations',columns=['Grid','Channel','User RX (MHz)','User TX (MHz)','User offset (kHz)'],rows=[[r['profile'],r['channel'],mhz(r['rx']),mhz(r['tx']),r['offset']/1000] for r in pairs]))
 for band,f,mode in [('2m',144.05,'CW'),('2m',144.5,'SSTV'),('2m',144.6,'RTTY / data'),('2m',145.375,'Digital voice'),('70cm',432.05,'CW'),('70cm',432.2,'SSB'),('70cm',432.5,'APRS'),('70cm',433.4,'SSTV'),('70cm',433.45,'Digital voice'),('23cm',1296.2,'Narrowband'),('23cm',1296.5,'SSTV'),('23cm',1296.6,'RTTY / data'),('23cm',1297.5,'FM'),('13cm',2320.2,'SSB'),('5cm',5760.2,'Narrowband'),('3cm',10368.2,'Narrowband'),('12cm',24048.2,'Narrowband'),('6mm',47088.2,'Narrowband')]:
  add('activity-'+str(hz(f)),f'{band} {mode} activity centre',f,f,'Amateur radio','Regional operating convention; not an exclusive channel.','VHF2026 ANCOM139',scope='ITU Region 1 / national rules apply',status='IARU activity reference',mode=mode,details='Check occupied bandwidth, local coordination, individual authorization and current sharing restrictions.',related=[band]);D[-1]['source_locator']='IARU Handbook 10.03, sections 7.4–7.12'
 for f in [3.705,3.760,7.110,14.300,18.160,21.360,28.360,145.225]:
  add('ham-emergency-'+str(hz(f)),'Amateur emergency communication reference',f,f,'Amateur radio','Romanian recommended emergency communication centre, not an exclusive frequency.','ANCOM139 ANCOM139TEXT',status='National recommendation (2022)',mode='Voice / emergency',details='Priority for genuine emergency traffic; not an emergency dispatch service. Observe the licence and local coordination.');D[-1]['source_locator']='Decision 139/2022 Art. I(24), Annex V(3)'
 for band in ('160m','80m','40m','30m','20m','17m','15m','12m','10m','6m','2m','70cm'):
  d=by[band];f=next((r[0] for t in d['table'] if t['title'].startswith('Selected activity') for r in t['rows'] if 'FT8' in r[1]),None)
  if f:
   add('ft8-'+band,'FT8 · '+band,float(f),float(f),'Amateur radio','Selected USB dial convention; not the signal centre or a licence.','WSJTX HF VHF',scope='International convention / national rules apply',status='Selected software convention',mode='FT8, digital',details='Signal frequency is dial plus audio tone. Check the installed WSJT-X working frequency list, band plan and occupied signal edges.',related=[band]);D[-1]['source_locator']='Inherited selected dial frequency; current software defaults not independently audited'
 for d in D:
  d['sources']=list(dict.fromkeys(d['sources']))
