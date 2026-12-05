from pathlib import Path
import json, re, html, csv, io
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
S={
'TNABF':('ANCOM – National frequency allocation table','https://www.ancom.ro/reglementare-ro/spectru-radio-ro/tnabf-3/'),
'ITU':('ITU – Radio Regulations / Article 5','https://www.itu.int/hub/publication/r-reg-rr5-2024/'),
'EFIS':('CEPT – European Frequency Information System','https://efis.cept.org/'),
'ROHAM':('ANCOM – Amateur service, consolidated March 2022','https://www.ancom.ro/decizie/decizie-nr-245-2017-privind-reglementarea-serviciului-de-amator-text-consolidat-neoficial-cuprinzand-prevederile-in-vigoare-la-data-de-31-martie-2022/'),
'HF':('IARU Region 1 – HF band plans','https://www.iaru-r1.org/on-the-air/band-plans/'),
'VHF':('IARU Region 1 – VHF and higher band planning','https://www.iaru-r1.org/about-us/committees-and-working-groups/vhf-uhf-shf-committee-c5/vhf-up-bandplanning/'),
'SRD':('ANCOM – Radio interfaces, including non-specific SRD','https://www.ancom.ro/category/reglementare-ro/echipamente-ro-10006/echipamente-radio/reglementari-cu-privire-la-interfete/'),
'CEPTSRD':('CEPT – ERC Recommendation 70-03','https://docdb.cept.org/document/845'),
'CB':('CEPT – ECC Decision (11)03, CB radio','https://docdb.cept.org/document/430'),
'PMR':('CEPT – ECC Decision (15)05, PMR446','https://docdb.cept.org/document/448'),
'MESH':('MeshCore Romania – community settings','https://meshcore.com.ro/en/setari.html'),
'WAN':('The Things Network – EU863–870 channels','https://www.thethingsnetwork.org/docs/lorawan/regional-parameters/eu868/'),
'APRS':('ÖVSV – Austrian 70 cm band plan','https://www.oevsv.at/funkbetrieb/ukw-referat/plan/Bandplan-70cm/'),
'FT8':('WSJT-X – documentation','https://wsjt.sourceforge.io/wsjtx.html'),
'AVI':('EUROCONTROL – 8.33 kHz channel spacing','https://www.eurocontrol.int/publication/eurocontrol-guidelines-guid-174-833-khz-channel-spacing-military-operators'),
'5G':('ANCOM – 5G overview','https://infocentru.ancom.ro/en/5g-technology/')}
C={'Amateur radio':'#38bda0','Military & government':'#a7ad6d','Aviation':'#6aa8ee','Maritime':'#8c92ee','Broadcasting':'#e8b85b','LoRa & IoT':'#bc89f4','Cellular':'#ee926c','Satellite & navigation':'#e284bf','Personal radio':'#72c2d1','Wireless':'#cfce78','Scientific':'#b1a7c7','Radar':'#f08085','Industrial & SRD':'#e2a56d','Fixed & mobile':'#8b9bb1','Emergency & safety':'#fa9e9e','Spectrum overview':'#899fb9'}
D=[]
def hz(n):return int(Decimal(str(n))*1000000)
def add(id,name,a,b,c,desc,src='TNABF EFIS',scope='Romania / Region 1',status='Overview',mode='',details='',table=None, related=None):
 D.append(dict(id=id,title=name,low=hz(a),high=hz(b),category=c,description=desc,sources=src.split(),scope=scope,status=status,modes=mode,details=details,table=table or [],related=related or []))
# Complete physical spectrum coverage, explicitly not a complete allocation database.
for id,a,b,name,desc in [('vlf',.02,.03,'VLF','Long-range ground-wave and waveguide propagation; specialised communications and science.'),('lf',.03,.3,'LF','Ground-wave reception, time signals, navigation and low-frequency services.'),('mf',.3,3,'MF','AM broadcasting, maritime communications and amateur operation.'),('hf',3,30,'HF','Ionospheric skywave supports regional and intercontinental communication.'),('vhf',30,300,'VHF','Line-of-sight and occasional enhanced propagation; broadcast, aviation and amateur radio.'),('uhf',300,3000,'UHF','Mobile networks, short-range devices, radar, navigation and satellite services.'),('shf',3000,30000,'SHF','Microwave links, radar, satellite and high-throughput wireless.'),('ehf',30000,100000,'EHF (atlas portion)','Millimetre waves; directional antennas, atmospheric attenuation and high-capacity links.')]:
 add(id,name,a,b,'Spectrum overview',desc,'ITU TNABF EFIS',status='Physical spectrum',details='This is an engineering frequency classification clipped to the atlas scope. It is not a legal allocation. Browse overlapping service entries below; gaps in the catalogue do not imply unallocated spectrum.')
# Amateur ranges and practical operating plans, with limits separately labelled.
A=[('2200m','2200 m',.1357,.1378,'Secondary; 1 W radiated reference','Very narrow CW and weak-signal modes. Electrically short antennas have low efficiency.'),('630m','630 m',.472,.479,'Secondary; 1 W radiated reference','CW and narrow data; ground-wave and night-time skywave.'),('160m','160 m',1.81,2,'Mixed primary/secondary; 100 W PEP reference','Night-time HF, high atmospheric noise and large antennas.'),('80m','80 m',3.5,3.8,'Primary; 100 W PEP reference','Regional/NVIS and night-time long-distance operation.'),('60m','60 m',5.3515,5.3665,'Secondary; separate band authorization','Regional HF; confirm individual permission and EIRP limit.'),('40m','40 m',7,7.2,'Primary; 100 W PEP reference','Regional and DX skywave; often useful day and night.'),('30m','30 m',10.1,10.15,'Secondary; 100 W PEP reference','Narrow CW and data; no routine voice in the IARU plan.'),('20m','20 m',14,14.35,'Primary; 100 W PEP reference','Popular daytime and long-distance HF band.'),('17m','17 m',18.068,18.168,'Primary; 100 W PEP reference','Narrow WARC band; daylight DX.'),('15m','15 m',21,21.45,'Primary; 100 W PEP reference','Daytime DX; strongly affected by solar conditions.'),('12m','12 m',24.89,24.99,'Primary; 100 W PEP reference','WARC band; strong solar-cycle dependence.'),('10m','10 m',28,29.7,'Primary; 100 W PEP reference','HF DX and local FM; repeater channels in the upper band.'),('6m','6 m',50,52,'Secondary; 100 W PEP reference','Sporadic-E, tropospheric and meteor-scatter opportunities.'),('4m','4 m',70,70.3,'Secondary; individual authorization; 20 W reference','Romanian upper edge differs from the wider IARU plan.'),('2m','2 m',144,146,'Primary; 100 W PEP reference','Local FM, repeaters, SSB, EME, APRS and satellites.'),('70cm','70 cm',431.2,440,'Primary; 50 W PEP reference','Romanian lower edge is 431.2 MHz, unlike the 430 MHz regional plan.'),('23cm','23 cm',1240,1300,'Secondary; 50 W PEP reference','Microwave weak signals, FM and experimental links; check updated RNSS protection.'),('13cm','13 cm',2300,2450,'Secondary; 50 W PEP reference','Shared microwave spectrum; portions overlap 2.4 GHz wireless.'),('5cm','5 cm',5650,5850,'Secondary; 50 W PEP reference','Directional microwave links and experimental radio.'),('3cm','3 cm',10000,10500,'Secondary; 50 W PEP reference','Microwave weak signals; directional antennas and frequency stability.'),('12cm','1.2 cm',24000,24250,'Mixed primary/secondary; 50 W PEP reference','Short-wavelength microwave operation; shared ISM spectrum.'),('6mm','6 mm',47000,47200,'Primary; 50 W PEP reference','Millimetre-wave experiments require accurate alignment.'),('4mm','4 mm',75500,81500,'Mixed primary/secondary; 50 W PEP reference','Shared millimetre-wave band; 77.5–78 GHz primary in the 2022 reference.')]
plans={
'160m':'1810-1838 CW|1838-1840 Narrow data|1840-1843 All modes / data|1843-2000 All modes',
'80m':'3500-3570 CW|3570-3580 Narrow data 200 Hz|3580-3600 Data 500 Hz|3600-3800 All modes',
'60m':'5351.5-5354 CW / narrow data|5354-5366 All modes 2700 Hz|5366-5366.5 Weak signals 20 Hz',
'40m':'7000-7040 CW|7040-7050 Narrow data|7050-7060 All modes / data|7060-7200 All modes',
'30m':'10100-10130 CW|10130-10150 Narrow data',
'20m':'14000-14070 CW|14070-14099 Narrow data|14099-14101 Beacons|14101-14350 All modes (data first)',
'17m':'18068-18095 CW|18095-18109 Narrow data|18109-18111 Beacons|18111-18168 All modes',
'15m':'21000-21070 CW|21070-21110 Narrow data|21110-21120 Wider data|21120-21149 Narrow data|21149-21151 Beacons|21151-21450 All modes',
'12m':'24890-24915 CW|24915-24929 Narrow data|24929-24931 Beacons|24931-24990 All modes',
'10m':'28000-28070 CW|28070-28190 Narrow data|28190-28225 Beacons|28225-28300 Beacons / all modes|28300-29100 All modes|29100-29200 FM simplex|29200-29300 Data|29300-29510 Satellite|29510-29520 Guard|29520-29590 Repeater inputs|29620-29700 Repeater outputs'}
ft={'160m':1.840,'80m':3.573,'40m':7.074,'30m':10.136,'20m':14.074,'17m':18.100,'15m':21.074,'12m':24.915,'10m':28.074,'6m':50.313,'2m':144.174,'70cm':432.174}
V={
'2m': [('144.000–144.025','Satellite downlink','2.7 kHz'),('144.025–144.100','CW','500 Hz'),('144.100–144.150','CW / MGM / EME','500 Hz'),('144.150–144.400','SSB, CW, narrow digital','2.7 kHz'),('144.400–144.490','Beacons','500 Hz'),('144.491–144.493','Experimental weak signal','500 Hz'),('144.500–144.794','All modes, RTTY, SSTV','20 kHz'),('144.794–144.9625','Digital / APRS / DV','12 kHz'),('144.975–145.194','Repeater inputs','12 kHz'),('145.194–145.206','Space communications','12 kHz'),('145.206–145.5625','FM/DV simplex','12 kHz'),('145.575–145.7935','Repeater outputs','12 kHz'),('145.794–145.806','Space communications','12 kHz'),('145.806–146.000','Satellite','12 kHz')],
'70cm':[('431.2–432','Repeater input options','Coordination required'),('432–432.400','CW / SSB / narrow data','2.7 kHz'),('432.400–432.490','Beacons','500 Hz'),('432.500–433.3875','Data and repeater options','Shared'),('433.400–433.5875','FM/DV simplex','See IARU'),('434.000–434.5875','All-mode / data','See IARU'),('434.600–434.9875','Repeater output options','See IARU'),('435–438','Satellite / limited experimental data','Satellite priority'),('438–440','Repeaters / links / data','See IARU')],
'6m':[('50.000–50.100','CW / beacons','See IARU'),('50.100–50.300','SSB / CW','See IARU'),('50.300–50.400','Narrow digital','See IARU'),('50.400–50.500','Beacons','See IARU'),('50.500–50.700','All-mode / image / data','See IARU'),('50.710–50.890','Repeater outputs (option)','See IARU'),('51.210–51.390','Repeater inputs','See IARU'),('51.410–51.590','FM/DV simplex','See IARU'),('51.810–51.990','Repeater outputs (option)','See IARU')],
'4m':[('70.000–70.100','Beacons / CW / MGM','See IARU'),('70.100–70.250','SSB / CW / narrow data','See IARU'),('70.250–70.294','AM/FM','See IARU'),('70.294–70.300','Clipped regional channel edge','Do not exceed edge')]}
for id,name,a,b,priv,desc in A:
 t=[]
 if id in plans:t.append({'title':'IARU operating segments (summary, kHz)','columns':['Frequency (kHz)','Preferred use'],'rows':[x.split(' ',1) for x in plans[id].split('|')]})
 if id in V:t.append({'title':'Regional operating segments (summary, MHz)','columns':['Frequency (MHz)','Preferred use','Bandwidth / note'],'rows':V[id]})
 f=[]
 if id in ft:f.append([f'{ft[id]:.3f}','FT8 USB dial convention'])
 if id=='2m':
  f += [['144.050','CW calling'],['144.300','SSB calling'],['144.500','SSTV'],['144.600','RTTY/data'],['144.800','European APRS'],['145.375','DV calling'],['145.500','FM calling']]
  t.append({'title':'2 m FM repeater pairs – channel plan, not active stations','columns':['Repeater input / user TX (MHz)','Repeater output / user RX (MHz)','User offset'],'rows':[[f'{145+i*.0125:.4f}',f'{145.6+i*.0125:.4f}','−600 kHz'] for i in range(16)]})
 if id=='70cm':f += [['432.050','CW activity'],['432.200','SSB activity'],['433.400','SSTV'],['433.450','DV calling'],['433.500','FM calling'],['433.775 / 433.900','Austrian LoRa APRS example – not Romanian assignment']]
 if id=='10m':t.append({'title':'10 m FM repeater channel pairs','columns':['Input (MHz)','Output (MHz)','User offset'],'rows':[[f'{29.52+i*.01:.3f}',f'{29.62+i*.01:.3f}','−100 kHz'] for i in range(8)]})
 if f:t.append({'title':'Selected activity frequencies (not exclusive)','columns':['Frequency (MHz)','Convention'],'rows':f})
 add(id,name,a,b,'Amateur radio',desc,'ROHAM '+('HF' if b<30 else 'VHF')+(' FT8' if id in ft else ''),status='National range / band-plan summary',mode='CW, digital'+(', SSB, FM, DV' if b>=28 else ', SSB' if id not in ['2200m','630m','30m'] else ''),details=priv+'. These are 2022 Class III reference values, not blanket permission. Confirm current ANCOM authorization, sharing and special conditions. Regional IARU recommendations are not legislation. '+('The 433 MHz experimental-data boundary in the prior handbook was inconsistent; this site deliberately omits an exact interval there.' if id=='70cm' else 'The mode table is a practical summary, not a verbatim or exhaustive plan; consult the current IARU publication.'),table=t,related=['lora433','lora-aprs'] if id=='70cm' else [])
# Other bands and services. Frequencies in MHz.
raw='''time-lf|LF standard time signals|0.06|0.0775|Scientific|MSF 60 kHz and DCF77 77.5 kHz are individual receive examples, not a continuous allocation.
longwave|Long-wave broadcasting|0.1485|0.2835|Broadcasting|European broadcast range; 9 kHz raster; actual stations vary.
navtex|NAVTEX / maritime MF|0.49|0.518|Maritime|Selected NAVTEX centres: 490 and 518 kHz. Not a continuous NAVTEX-only allocation.
mediumwave|Medium-wave broadcasting|0.5265|1.6065|Broadcasting|AM broadcasting, commonly 9 kHz channel raster in Europe.
marine-hf|Maritime MF/HF|2|30|Maritime|Selected maritime assignments within HF/MF, not the whole range; consult ITU Appendix 17 and national rules.
shortwave49|49 m shortwave broadcast|5.9|6.2|Broadcasting|International AM/DRM broadcasting.
shortwave41|41 m shortwave broadcast|7.2|7.45|Broadcasting|Regional constraints and individual broadcast assignments apply.
shortwave31|31 m shortwave broadcast|9.4|9.9|Broadcasting|International shortwave broadcasting.
shortwave25|25 m shortwave broadcast|11.6|12.1|Broadcasting|International shortwave broadcasting.
shortwave22|22 m shortwave broadcast|13.57|13.87|Broadcasting|International shortwave broadcasting.
shortwave19|19 m shortwave broadcast|15.1|15.8|Broadcasting|International shortwave broadcasting.
shortwave16|16 m shortwave broadcast|17.48|17.9|Broadcasting|International shortwave broadcasting.
shortwave13|13 m shortwave broadcast|21.45|21.85|Broadcasting|International shortwave broadcasting.
nfc|NFC / HF RFID|13.553|13.567|Industrial & SRD|13.56 MHz nominal carrier; inductive coupling, application-specific emission limits.
ism27|27 MHz ISM|26.957|27.283|Industrial & SRD|27.12 MHz nominal ISM centre; not general transmitter authorization.
land-vhf|VHF land mobile overview|30|87.5|Fixed & mobile|Multiple national fixed/mobile and specialised allocations; not a single exclusive band.
fm|FM broadcast|87.5|108|Broadcasting|Wideband FM; station assignments and spacing differ nationally.
vor|VOR / ILS localizer|108|117.975|Aviation|Aeronautical radionavigation; VOR and ILS share designated channels.
airband|Civil aviation voice|117.975|137|Aviation|AM voice; 8.33 or 25 kHz channel arrangements as applicable. Channel designators may differ from carrier frequency.
weather-sat|VHF satellite downlink overview|137|138|Satellite & navigation|Selected weather and other satellite downlinks; verify operational status separately.
land-mobile|Land mobile VHF overview|146|174|Fixed & mobile|Shared land mobile, maritime and other assignments, not exclusive.
marine-vhf|Marine VHF|156|162.05|Maritime|Channelized maritime voice and data; channel 16 distress voice 156.800 MHz, channel 70 DSC 156.525 MHz.
ais|AIS|161.975|162.025|Maritime|AIS 1 and AIS 2 are discrete centre frequencies 161.975 and 162.025 MHz.
dab|VHF Band III / DAB+|174|230|Broadcasting|Digital broadcasting; individual national multiplexes differ.
military-air|Government / military aeronautical context|225|400|Military & government|Broad public aeronautical spectrum context. Shared services and country-specific allocations; not an operational frequency list or an exclusive military band.
meteo|Meteorological aids overview|400|406|Scientific|Radiosondes and meteorological observations in designated segments.
beacons|406 MHz distress beacons|406|406.1|Emergency & safety|Satellite distress beacons; protected safety service. No casual test transmission.
land-uhf|UHF land mobile overview|440|470|Fixed & mobile|Fixed/mobile allocations and PMR446 overlap; national rules apply.
dvbt|UHF terrestrial TV|470|694|Broadcasting|Digital TV with European 8 MHz raster; regional assignments vary.
mobile700|700 MHz mobile broadband|694|790|Cellular|Harmonised mobile broadband context; not all frequencies are paired mobile channels.
lte20dl|LTE Band 20 downlink|791|821|Cellular|Base-station downlink range; paired with 832–862 MHz uplink.
lte20ul|LTE Band 20 uplink|832|862|Cellular|Terminal uplink range; paired with 791–821 MHz downlink.
rfid868|UHF RFID|865|868|Industrial & SRD|RFID reader channels and access requirements differ from generic LoRa/SRD rules.
gsm900ul|E-GSM 900 uplink|880|915|Cellular|Terminal uplink; actual technologies and licences vary.
gsm900dl|E-GSM 900 downlink|925|960|Cellular|Base-station downlink; actual technologies and licences vary.
dme|DME / aeronautical radionavigation|960|1215|Aviation|Navigation and surveillance in sub-bands; protected aviation service.
adsb|ADS-B 1090 ES|1090|1090|Aviation|1090 MHz nominal carrier; Mode S extended squitter.
gnss-l5|GNSS L5 / E5|1164|1215|Satellite & navigation|GPS L5 / Galileo E5a at 1176.45 MHz; Galileo E5b at 1207.14 MHz.
gnss-l2|GNSS L2 context|1215|1300|Satellite & navigation|GPS L2 1227.60 MHz; Galileo E6 1278.75 MHz. Not exclusive GNSS spectrum throughout.
hydrogen|Hydrogen line / passive band|1400|1427|Scientific|Protected passive observations; neutral hydrogen line near 1420.40575 MHz.
gnss-l1|GNSS L1 / E1|1559|1610|Satellite & navigation|GPS L1 and Galileo E1 1575.42 MHz. Receive/navigation service.
lte3ul|1800 MHz cellular uplink|1710|1785|Cellular|LTE band 3 and related 1800 MHz deployments.
lte3dl|1800 MHz cellular downlink|1805|1880|Cellular|Paired base-station range.
dect|DECT|1880|1900|Wireless|European cordless communications band.
lte1ul|2100 MHz cellular uplink|1920|1980|Cellular|LTE band 1 / UMTS / NR deployments subject to licences.
lte1dl|2100 MHz cellular downlink|2110|2170|Cellular|Paired base-station range.
wifi24|2.4 GHz Wi-Fi / Bluetooth|2400|2483.5|Wireless|Shared RLAN, Bluetooth, Zigbee and other short-range devices.
mobile26|2.6 GHz mobile broadband|2500|2690|Cellular|Paired and unpaired mobile arrangements within the range.
radar-s|S-band radar context|2700|2900|Radar|Public radiolocation and aeronautical radar allocation context; not operational assignments.
n78|5G NR n78|3300|3800|Cellular|Standard NR operating band; Romanian harmonised/licensed portions differ from entire standard band.
altimeter|Aircraft radio altimeters|4200|4400|Aviation|Protected radio-altimeter band.
wifi5a|5 GHz RLAN lower|5150|5350|Wireless|European RLAN sub-bands with indoor and power restrictions.
wifi5b|5 GHz RLAN upper|5470|5725|Wireless|DFS/TPC and radar protection as applicable.
wifi6|6 GHz RLAN (EU lower)|5945|6425|Wireless|Low-power indoor and very-low-power categories; verify current interface.
microwave|Microwave fixed links overview|6000|42000|Fixed & mobile|Fixed-service links occur in selected channelized bands, not this entire interval.
ku|Ku satellite TV downlink|10700|12750|Satellite & navigation|Common European satellite television reception range.
ku-up|Ku satellite uplink context|13750|14500|Satellite & navigation|Fixed satellite uplink portions; licensed earth stations.
ka-down|Ka satellite downlink context|17700|21200|Satellite & navigation|Selected fixed-satellite downlinks; terrestrial sharing varies.
radar24|24 GHz short-range radar context|24050|24250|Radar|Application-specific radar rules; ISM designation alone is insufficient.
n258|26 GHz mobile broadband (EU)|24250|27500|Cellular|Harmonisation and consultation do not establish active deployment.
ka-up|Ka satellite uplink context|27500|30000|Satellite & navigation|Selected fixed-satellite and other shared services.
mobile42|42 GHz harmonisation context|40500|43500|Cellular|European harmonisation context; national licensing and coexistence apply.
wigig|60 GHz wireless|57000|71000|Wireless|Short-range directional wireless and fixed links under application-specific conditions.
eband1|E-band fixed links (lower)|71000|76000|Fixed & mobile|Directional point-to-point links; national channel and licensing rules.
autoradar|Automotive radar|76000|81000|Radar|Vehicle radar under relevant technical rules; shared with other services.
eband2|E-band fixed links (upper)|81000|86000|Fixed & mobile|Directional point-to-point links; national channel and licensing rules.
passive86|Millimetre-wave passive science context|86000|92000|Scientific|Passive sensing and radio astronomy in protected portions; not exclusive throughout.'''
for line in raw.splitlines():
 id,name,a,b,c,desc=line.split('|'); src='TNABF EFIS ITU';
 if c=='Wireless' or c=='Industrial & SRD' or id=='autoradar':src='SRD CEPTSRD TNABF'
 if c=='Cellular':src='TNABF EFIS 5G'
 if id in ('airband','military-air'):src='TNABF EFIS AVI'
 add(id,name,a,b,c,desc,src,status='Illustrative service range',mode='AM' if id in ('airband','mediumwave','longwave') else 'FM' if id=='fm' else '',details='This entry is a curated orientation range or reference signal, not a complete national allocation or station assignment. Verify exact boundaries, footnotes and applicable national conditions in the linked official resources.')
# Channel directories
cb=[26965,26975,26985,27005,27015,27025,27035,27055,27065,27075,27085,27105,27115,27125,27135,27155,27165,27175,27185,27205,27215,27225,27255,27235,27245]+list(range(27265,27406,10))
add('cb','CB radio – 40 channels',26.96,27.41,'Personal radio','European Citizens Band voice channels. Channel 22 is a Romanian road-traffic convention.','CB SRD',status='Harmonised interface / channel plan',mode='AM, FM, SSB',details='CEPT reference power: 4 W AM/FM and 12 W SSB PEP subject to measurement definition and national equipment rules. Channel 23 is deliberately out of frequency order. Exemption applies only to compliant equipment.',table=[{'title':'All 40 CB channels','columns':['Channel','Centre (MHz)','Note'],'rows':[[i+1,f'{v/1000:.3f}','Romanian road convention' if i==21 else 'Emergency convention varies' if i==8 else ''] for i,v in enumerate(cb)]}])
add('pmr446','PMR446 – 16 analogue channels',446,446.2,'Personal radio','Portable short-range voice, 12.5 kHz analogue channel grid.','PMR SRD',status='Harmonised interface / channel plan',mode='FM, digital voice',details='Reference 500 mW ERP, integral antenna, compliant portable devices. Verify latest national interface and 2026 ECC amendment. No fixed repeaters under standard PMR446 exemption.',table=[{'title':'Analogue FM centres','columns':['Channel','Centre (MHz)'],'rows':[[i+1,f'{446.00625+i*.0125:.5f}'] for i in range(16)]},{'title':'6.25 kHz digital grid (where applicable)','columns':['Channel index','Centre (MHz)'],'rows':[[i+1,f'{446.003125+i*.00625:.6f}'] for i in range(32)]}])
add('lora433','433 MHz SRD / LoRa',433.05,434.79,'LoRa & IoT','Shared SRD band; overlaps amateur 70 cm but follows distinct regulatory conditions.','SRD CEPTSRD ROHAM',status='Interface reference',mode='CSS, FSK',details='Selected non-specific SRD reference: 10 mW ERP with ≤10% duty-cycle option. Other categories and access rules exist. Consult current RO-IR SRD-01. Amateur authorization is not an SRD exemption.',related=['70cm','lora-aprs','eu868'])
add('lora-aprs','Amateur LoRa APRS (example)',433.775,433.9,'Amateur radio','Austrian community coordination example, not a Romanian assigned channel.','APRS VHF ROHAM',scope='Austria example / Romania not assigned',status='Community convention',mode='LoRa, APRS',details='433.775 MHz uplink and 433.900 MHz downlink, nominal 125 kHz examples. Confirm national amateur authorization, IARU recommendations and local coordination. Do not assume encryption or consumer mesh traffic is permitted on amateur frequencies.',related=['lora433','70cm'])
srdrows=[['433.05–434.79','10 mW ERP','≤10% option'],['868.0–868.6','25 mW ERP','≤1% option'],['868.7–869.2','25 mW ERP','≤0.1% option'],['869.4–869.65','500 mW ERP','≤10% option or qualifying mitigation'],['869.7–870','5 or 25 mW ERP','Category-dependent']]
add('eu868','EU868 SRD / LoRa',863,870,'LoRa & IoT','Multiple European SRD sub-bands, not a single permission with one power limit.','SRD CEPTSRD',status='Interface summary',mode='CSS, FSK',details='35 cm is an approximate wavelength, not a Romanian amateur allocation. Selected 2025 EU non-specific SRD conditions below; check current interface, spectrum access and equipment rules. The 433 MHz row is included for comparison.',table=[{'title':'Selected SRD conditions','columns':['Band (MHz)','Power reference','Access reference'],'rows':srdrows}],related=['meshcore','meshtastic','lorawan','lora433'])
add('meshcore','MeshCore EU narrow',869.618,869.618,'LoRa & IoT','Romanian community preset: 869.618 MHz, 62.5 kHz BW, SF8, CR 4/8.','MESH SRD',status='Community convention',mode='LoRa, CSS',details='Nominal occupied footprint: 869.58675–869.64925 MHz; only 750 Hz nominal margin to the 869.650 MHz upper edge. This is not a spectral-mask test. Selected SRD limit 500 mW ERP and 10% duty-cycle option; include forwarding, retransmissions and ACKs.',related=['eu868','meshtastic','lorawan'])
add('meshtastic','Meshtastic EU868 example',869.525,869.525,'LoRa & IoT','Common 250 kHz profile centre; software presets can change.','SRD CEPTSRD',status='Community example – verify preset',mode='LoRa, CSS',details='Nominal 250 kHz footprint 869.400–869.650 MHz. Verify current project regional settings, oscillator tolerance and applicable access restrictions.',related=['eu868','meshcore'])
add('lorawan','LoRaWAN EU863–870',863,870,'LoRa & IoT','Network regional profile, distinct from peer-to-peer mesh.','WAN SRD',status='Protocol reference',mode='LoRa, FSK',details='Default join/uplink channels 868.1, 868.3 and 868.5 MHz; common RX2 default 869.525 MHz. Check current LoRa Alliance RP002 and network operator profile. Duty cycle and EIRP/ERP rules remain applicable.',table=[{'title':'Default reference channels','columns':['Frequency (MHz)','Role'],'rows':[['868.1','Default uplink'],['868.3','Default uplink'],['868.5','Default uplink'],['869.525','Default RX2']]}],related=['eu868','meshcore'])
from expanded import expand
expand(D,S,add,hz)
from amateur import expand_amateur
expand_amateur(D,S,add,hz)
from services import expand_services
expand_services(D,S,add,hz)
from lora_data import expand_lora
expand_lora(D,S,add,hz)
# Verify integer boundaries, unique IDs, references and channel counts.
assert len({d['id'] for d in D})==len(D)
assert all(20000<=d['low']<=d['high']<=100000000000 and all(s in S for s in d['sources']) for d in D)
assert len(cb)==40 and len(set(cb))==40 and cb[22]==27255 and cb[-1]==27405
assert all(r in {d['id'] for d in D} for d in D for r in d['related'])
D.sort(key=lambda d:(d['low'],d['high'],d['title']))
(ROOT/'assets/data.js').write_text('window.ATLAS='+json.dumps({'entries':D,'categories':C,'sources':S},ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
(ROOT/'assets/data.json').write_text(json.dumps({'entries':D,'categories':C,'sources':S},ensure_ascii=False,indent=2),encoding='utf-8')
with (ROOT/'assets/frequencies.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f);w.writerow(['id','title','low_hz','high_hz','category','status','scope','sources']);w.writerows([[d[k] for k in ('id','title','low','high','category','status','scope')]+[';'.join(d['sources'])] for d in D])
def esc(x):return html.escape(str(x),quote=True)
def freq(n):
 if n==0:return '0 Hz'
 unit,scale=next((u,s) for u,s in [('GHz',10**9),('MHz',10**6),('kHz',1000),('Hz',1)] if n>=s);return f'{n/scale:.9f}'.rstrip('0').rstrip('.')+' '+unit
def interval(d):return freq(d['low']) if d['low']==d['high'] else freq(d['low'])+' – '+freq(d['high'])
def shell(title,body,sub=False):
 p='../' if sub else './'
 return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} | RF Spectrum Atlas</title><link rel="stylesheet" href="{p}assets/style.css"><script defer src="{p}assets/theme.js"></script></head><body><header class="top"><a class="brand" href="{p}index.html"><span class="mark">▥</span><span>RF<span class="accent"> ATLAS</span><small>SPECTRUM FIELD GUIDE</small></span></a><nav><a href="{p}index.html">Explorer</a><a href="{p}national.html">National table</a><a href="{p}calculators.html">RF tools</a><a href="{p}sources.html">Sources</a><button id="theme" aria-label="Toggle color theme">◐</button></nav></header><main>{body}</main><footer><span>RF Spectrum Atlas · Romania / ITU Region 1 · v0.3 · curated reference</span><span>Educational reference · Not transmission authorization</span></footer></body></html>'''
for d in D:
 m=(d['low']+d['high'])/2; wavelength=299792458/m
 source=''.join(f'<li><a href="{esc(S[s][1])}">{esc(S[s][0])}</a></li>' for s in d['sources'])
 segments=d.get('segments',[])
 chart=''
 if segments:
  width=d['high']-d['low']; colors={'CW':'#a98de6','Data':'#39bca0','Beacon':'#e6b658','FM':'#72bdf1','Other':'#8c9fb8'}
  def color(m):return colors['CW'] if m.startswith('CW') else colors['Beacon'] if 'Beacon' in m or 'beacon' in m else colors['FM'] if 'FM' in m or 'Repeater' in m else colors['Data'] if 'data' in m.lower() else colors['Other']
  rects=''.join(f'<rect x="{(v["low"]-d["low"])/width*1000:.3f}" y="4" width="{max(2,(v["high"]-v["low"])/width*1000):.3f}" height="30" rx="1" fill="{color(v["mode"])}"><title>{esc(v["mode"])} · {esc(freq(v["low"]))} – {esc(freq(v["high"]))}</title></rect>' for v in segments)
  chart='<section class="panel"><h2>Operating segment map</h2><svg viewBox="0 0 1000 40" role="img" aria-label="Band segments" style="width:100%;height:auto">'+rects+'</svg><div class="segment-legend">'+''.join(f'<span><i style="background:{c}"></i>{k}</span>' for k,c in colors.items())+'</div><p class="notice">Linear frequency axis; hover for labels. Centre channels have exaggerated widths.</p></section>'
 tables=''.join('<section class="panel"><h2>'+esc(t['title'])+'</h2><div class="table-scroll"><table><thead><tr>'+''.join('<th>'+esc(x)+'</th>' for x in t['columns'])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(x)+'</td>' for x in row)+'</tr>' for row in t['rows'])+'</tbody></table></div></section>' for t in d['table'])
 related=[x for x in D if x['id']!=d['id'] and (x['id'] in d['related'] or (x['category']!='Spectrum overview' and x['low']<=d['high'] and x['high']>=d['low']))][:16]
 rel=''.join(f'<a class="related" href="{esc(x["id"])}.html"><b>{esc(x["title"])}</b><span>{esc(interval(x))}</span></a>' for x in related)
 body=f'''<a class="back" href="../index.html">← Spectrum explorer</a><section class="detail-hero" style="--cat:{C[d['category']]}"><div class="eyebrow">{esc(d['category'])} / {esc(d['scope'])}</div><h1>{esc(d['title'])}</h1><div class="bigfreq">{esc(interval(d))}</div><p>{esc(d['description'])}</p><span class="tag">{esc(d['status'])}</span></section><div class="metrics"><div><small>Bandwidth / span</small><strong>{esc(freq(d['high']-d['low'])) if d['high']!=d['low'] else 'Centre only'}</strong></div><div><small>Centre wavelength</small><strong>{wavelength:.4g} m</strong></div><div><small>Quarter wave (free space)</small><strong>{wavelength/4:.4g} m</strong></div></div><section class="panel"><h2>Operating context & constraints</h2><p>{esc(d['details'])}</p><p><b>Modes:</b> {esc(d['modes'] or 'Application-dependent')}</p></section>{chart}{tables}<section class="panel"><h2>Sources & evidence status</h2><p>Evidence locator: {esc(d['source_locator'])}. Legal authorization and other inherited records remain subject to review.</p><ul>{source}</ul></section>{'<section class="panel"><h2>Related / overlapping entries</h2><div class="related-grid">'+rel+'</div></section>' if rel else ''}'''
 (ROOT/'bands'/f'{d["id"]}.html').write_text(shell(d['title'],body+f'<p><a class="national-link" href="../national.html?q={(d["low"]+d["high"])/2:.1f}%20Hz">Check national allocation at band centre (partial)</a></p>',True),encoding='utf-8')
sourcehtml=''.join(f'<a class="related" href="{esc(v[1])}"><b>{esc(v[0])}</b><span>{esc(k)} · official or community reference</span></a>' for k,v in S.items())
(ROOT/'sources.html').write_text(shell('Sources',f'<div class="eyebrow">DOCUMENTATION</div><h1>Sources & methodology</h1><p class="lead">National rules take priority. IARU operating recommendations and community presets are separate from legal allocations.</p><section class="panel"><h2>Coverage and limitations</h2><p>The eight spectrum overview entries cover the continuous 20 kHz–100 GHz span. Other entries are curated reference ranges and selected operating plans; this is not a complete TNABF transcription. No listing establishes authorization to transmit. Military information is limited to public allocation context, not operational assignments.</p><p>For detailed Romanian allocation boundaries and footnotes, use TNABF and EFIS. The initial Romanian amateur privileges use the March 2022 consolidated rules; current legal restrictions, including microwave sharing, require confirmation. Data are integer Hz and ranges are inclusive for search convenience, not legal boundary interpretation.</p></section><div class="related-grid">{sourcehtml}</div>'),encoding='utf-8')
print(f'Generated {len(D)} detail pages, {len(S)} sources.')
