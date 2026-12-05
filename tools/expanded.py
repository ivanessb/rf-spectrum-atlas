"""Curated expansion; legal facts and band recommendations kept separate."""
def expand(D,S,add,hz):
 S.update({'HF2020':('IARU Region 1 HF plan, effective 2020-10-16','https://www.iaru-r1.org/wp-content/uploads/2021/06/hf_r1_bandplan.pdf'), 'EU2025':('EU 2025/105 – harmonised SRD conditions, annex','https://eur-lex.europa.eu/eli/dec_impl/2025/105/oj/eng'), 'TNABF2024':('ANCOM Decision 111/2024 – national allocation table','https://www.ancom.ro/decizie/decizia-ancom-nr-111-2024-privind-aprobarea-tabelului-national-de-atribuire-a-benzelor-de-frecvente-radio/'), 'MESHTASTIC':('Meshtastic – radio settings and regional defaults','https://meshtastic.org/docs/overview/radio-settings/'), 'ROS2025':('ANCOM – SRD national implementation information','https://www.ancom.ro/reglementare-ro/echipamente-ro-10006/echipamente-radio/reglementari-privind-dispozitivele-cu-raza-mica-de-actiune-srd/')})
 by={d['id']:d for d in D}
 # Each token is lower boundary, upper boundary, recommended bandwidth, and concise independent label.
 raw={
 '2200m':'135.7 137.8 200 CW / narrow data',
 '630m':'472 475 200 CW|475 479 500* Narrow data / CW',
 '160m':'1810 1838 200 CW|1838 1840 500 Narrow data|1840 1843 2700 Data / all modes|1843 2000 2700 All modes',
 '80m':'3500 3510 200 CW DX|3510 3560 200 CW contest|3560 3570 200 CW QRP|3570 3580 200 Narrow data|3580 3590 500 Narrow data|3590 3600 500 Automated data|3600 3620 2700 Automated data / all modes|3620 3650 2700 SSB / all modes|3650 3700 2700 All modes|3700 3775 2700 SSB / all modes|3775 3800 2700 DX / all modes',
 '60m':'5351.5 5354 200 CW / narrow data|5354 5366 2700 All modes (USB voice)|5366 5366.5 20 Weak signal',
 '40m':'7000 7040 200 CW|7040 7047 500 Narrow data|7047 7050 500 Automated narrow data|7050 7053 2700 Automated data|7053 7060 2700 Data|7060 7100 2700 All modes / SSB|7100 7130 2700 All modes|7130 7175 2700 SSB / all modes|7175 7200 2700 DX / all modes',
 '30m':'10100 10130 200 CW|10130 10150 500 Narrow data',
 '20m':'14000 14060 200 CW contest|14060 14070 200 CW QRP|14070 14089 500 Narrow data|14089 14099 500 Automated data|14099 14101 — Beacons|14101 14112 2700 Automated data|14112 14125 2700 Data|14125 14300 2700 All modes / SSB|14300 14350 2700 All modes',
 '17m':'18068 18095 200 CW|18095 18105 500 Narrow data|18105 18109 500 Automated data|18109 18111 — Beacons|18111 18120 2700 Automated data|18120 18168 2700 All modes',
 '15m':'21000 21070 200 CW|21070 21090 500 Narrow data|21090 21110 500 Automated data|21110 21120 2700 Automated data (no SSB)|21120 21149 500 Narrow data|21149 21151 — Beacons|21151 21450 2700 All modes',
 '12m':'24890 24915 200 CW|24915 24925 500 Narrow data|24925 24929 500 Automated data|24929 24931 — Beacons|24931 24940 2700 Automated data|24940 24990 2700 All modes',
 '10m':'28000 28070 200 CW|28070 28120 500 Narrow data|28120 28150 500 Automated data|28150 28190 500 Narrow data|28190 28199 — Regional beacons|28199 28201 — Worldwide beacons|28201 28225 — Continuous beacons|28225 28300 2700 Beacons / all modes|28300 28320 2700 Automated data|28320 29000 2700 All modes|29000 29100 — All modes|29100 29200 — FM simplex|29200 29300 — Data|29300 29510 — Satellite|29510 29520 — Guard|29520 29590 6000 Repeater input centres|29600 29600 6000 FM calling|29610 29610 6000 Simplex repeater|29620 29700 6000 Repeater outputs'}
 for id,s in raw.items():
  d=by[id]; d['sources'].append('HF2020'); rows=[]; seg=[]
  for token in s.split('|'):
   a,b,bw,mode=token.split(' ',3); rows.append([a if a==b else a+'–'+b,bw,mode]); seg.append({'low':int(float(a)*1000+.5),'high':int(float(b)*1000+.5),'mode':mode,'bandwidth':bw})
  d['segments']=seg; d['table']=[{'title':'IARU Region 1 operating recommendations (kHz) · 2020 edition','columns':['Frequency (kHz)','Recommended max BW (Hz)','Use'],'rows':rows}]+[t for t in d['table'] if not t['title'].startswith('IARU operating')]
  d['details']+=' The table is a concise guide to the 2020 regional plan; consult the original footnotes. A dash means not specified here, not unlimited legal bandwidth. *630 m: 500 Hz suggested rather than a fixed maximum. Channel-centre entries are not occupied-band edges.'
 # European interface categories as separate records; do not treat as individual authorization.
 rows=[('433-basic',433.05,434.79,1,'No specific duty-cycle limit in this EU row; other requirements still apply','44a'),('433-duty',433.05,434.79,10,'Duty cycle ≤10%','44b'),('434-narrow',434.04,434.79,10,'Bandwidth ≤25 kHz; duty cycle ≤100%','45c'),('862',862,863,25,'Duty cycle ≤0.1%; bandwidth ≤350 kHz','87'),('863',863,865,25,'Qualifying spectrum access/mitigation or duty cycle ≤0.1%','46a'),('865',865,868,25,'Qualifying spectrum access/mitigation or duty cycle ≤1%','47'),('868-low',868,868.6,25,'Qualifying spectrum access/mitigation or duty cycle ≤1%','48'),('868-high',868.7,869.2,25,'Qualifying spectrum access/mitigation or duty cycle ≤0.1%','50'),('869-highpower',869.4,869.65,500,'Qualifying spectrum access/mitigation or duty cycle ≤10%','54'),('869-lowpower',869.7,870,5,'No specific duty-cycle limit in this EU row; other requirements still apply','56a'),('869-duty',869.7,870,25,'Qualifying spectrum access/mitigation or duty cycle ≤1%','56b')]
 for ident,a,b,p,access,ref in rows:
  add('srd-'+ident,f'SRD {a:g}–{b:g} MHz · {p} mW ERP',a,b,'Industrial & SRD','Non-specific short-range device interface conditions; not an amateur allocation.','EU2025 SRD ROS2025',scope='EU harmonisation / check Romanian implementation',status='EU interface condition',mode='Application-dependent',details=f'EU Decision 2025/105 annex entry {ref}. Maximum ERP {p} mW. {access}. Verify national implementation, equipment conformity and applicable measurement requirements.',table=[{'title':'Interface parameters','columns':['Parameter','Value'],'rows':[['EU row',ref],['ERP',f'{p} mW'],['Access',access]]}],related=['lora433' if a<500 else 'eu868'])
  D[-1]['power_mw_erp']=p; D[-1]['source_locator']='EU 2025/105 annex row '+ref
 by['eu868']['sources']+=['EU2025','ROS2025'];by['eu868']['table']=[{'title':'Selected non-specific SRD rows (EU 2025/105)','columns':['Band (MHz)','ERP','Access','Annex row'],'rows':[[f'{a:g}–{b:g}',f'{p} mW',access,ref] for _,a,b,p,access,ref in rows]}]
 for id in ('lora433','meshcore','meshtastic','pmr446'):by[id]['sources'].append('EU2025')
 by['meshtastic']['sources'].append('MESHTASTIC'); by['meshtastic']['details']+=' The project documents LongFast at SF11, 250 kHz and CR 4/5. Its EU_868 software region is only 869.4–869.65 MHz, not the entire EU863–870 range.'
 add('meshtastic433','Meshtastic EU433 default',433.875,433.875,'LoRa & IoT','Documented default LongFast centre, not an exclusive channel.','MESHTASTIC EU2025 SRD',scope='EU software profile / verify local rules',status='Protocol reference',mode='LoRa, CSS',details='SF11, 250 kHz, CR 4/5 default example. Nominal span 433.750–434.000 MHz. Selected 10 mW ERP / 10% duty-cycle rule is distinct from amateur operation.',related=['lora433','70cm','meshtastic'])
 # Discrete reference frequencies instead of treating gaps between examples as allocated.
 for id,title,f,cat,desc,src,parent in [('dcf77','DCF77 time signal',.0775,'Scientific','Nominal carrier for time dissemination.','TNABF EFIS','time-lf'),('msf60','MSF time signal',.06,'Scientific','Nominal carrier for time dissemination.','TNABF EFIS','time-lf'),('aprs-eu','European APRS activity',144.8,'Amateur radio','Common VHF APRS activity centre; check local coordination.','VHF ROHAM','2m'),('fm-call-2m','2 m FM calling',145.5,'Amateur radio','Calling convention, not a private or exclusive channel.','VHF ROHAM','2m'),('ssb-call-2m','2 m SSB calling',144.3,'Amateur radio','Weak-signal calling convention.','VHF ROHAM','2m'),('fm-call-70cm','70 cm FM calling',433.5,'Amateur radio','Region 1 activity convention; national rules apply.','VHF ROHAM','70cm'),('gnss-gps-l1','GPS L1 / Galileo E1 carrier',1575.42,'Satellite & navigation','Nominal navigation signal carrier, receive-only reference.','TNABF EFIS','gnss-l1'),('gnss-gps-l5','GPS L5 / Galileo E5a carrier',1176.45,'Satellite & navigation','Nominal navigation signal carrier, receive-only reference.','TNABF EFIS','gnss-l5')]:
  add(id,title,f,f,cat,desc,src,status='Selected frequency reference',related=[parent]);D[-1]['source_locator']='Reference directory; exact frequency not independently audited'
 for id,d in by.items():
  if id in raw:d['source_locator']='IARU HF plan 2020, pp. 1–3; national privileges separately unverified'
  if id not in raw and 'source_locator' not in d:d['source_locator']='Reference links only; row-level audit pending'
 for d in D:d.setdefault('source_locator','Reference links only; row-level audit pending')
 # Direct VHF document reviewed; 6 m has alternative arrangements, not a single exclusive plan.
 S['VHF2020']=('IARU Region 1 VHF band plan, December 2020','https://www.iaru-r1.org/wp-content/uploads/2020/12/VHF-Bandplan.pdf')
 for id in ('2m','4m','6m'):
  d=by[id];d['sources'].append('VHF2020');d['source_locator']='IARU VHF plan December 2020, pp. 1–2; national privileges separately unverified'
  if id=='2m':
   t=next(t for t in d['table'] if t['title'].startswith('Regional operating'));d['segments']=[{'low':hz(r[0].split('–')[0]),'high':hz(r[0].split('–')[1]),'mode':r[1],'bandwidth':r[2]} for r in t['rows']];d['details']+=' Blank spaces in the chart are omitted from this source summary, not a declaration of unused spectrum.'
   t['rows']=[list(r) for r in t['rows']]
   for r in t['rows']:
    if r[0]=='145.575–145.7935':r[1]='FM/DV repeater outputs'
    if r[0]=='144.400–144.490':r[1]='CW/MGM beacons'
  elif id=='4m':
   t=next(t for t in d['table'] if t['title'].startswith('Regional operating'));t['rows']=[['70.000–70.090','Coordinated beacons','1000 Hz'],['70.090–70.100','Temporary / personal beacons','1000 Hz'],['70.100–70.250','SSB / CW / MGM','2700 Hz'],['70.250–70.294','AM/FM','12 kHz'],['70.294–70.300','FM segment clipped to national reference','12 kHz; occupied signal must fit']]
  else:
   t=next(t for t in d['table'] if t['title'].startswith('Regional operating'));t['rows']=[['50.000–50.100','CW / coordinated beacons','500 Hz'],['50.100–50.200','CW / SSB DX','2700 Hz'],['50.200–50.300','CW / SSB general','2700 Hz'],['50.300–50.400','Narrowband / MGM','2700 Hz'],['50.400–50.500','Beacons','1000 Hz'],['50.500–52.000','All modes (one arrangement)','12 kHz'],['50.710–50.890','Repeater output alternative','12 kHz'],['51.210–51.390','Repeater inputs','12 kHz'],['51.410–51.590','Simplex activity centres','See source'],['51.810–51.990','Repeater outputs','See source']];d['details']+=' The regional source presents alternative arrangements above 50.5 MHz; do not combine all options as one exclusive plan.'
 # Fix overly broad inherited descriptors and identify parent data as summary.
 by['70cm']['details']+=' The IARU site notes that its downloadable 432 MHz plan is based on an older handbook; this atlas has not independently audited every 70 cm segment.'
 for id in ('aprs-eu','fm-call-2m','ssb-call-2m'):
  d=next(x for x in D if x['id']==id);d['sources'].append('VHF2020');d['source_locator']='IARU VHF plan, p. 2 (December 2020)'
 for id in ('eu868','lora433','meshcore','meshtastic','pmr446'):
  by[id]['source_locator']='EU 2025/105 annex; software/community parameters separately referenced; Romanian interface check pending'
