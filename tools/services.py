"""Public civil safety and service references. No live assignments or dispatch details."""
SOURCES={
 'AIR833':('EUROCONTROL – 8.33 kHz implementation support','https://www.eurocontrol.int/function/833-khz-implementation-support'),
 'AIRAIXM':('EUROCONTROL AIXM – radio communication channel','https://ext.eurocontrol.int/aixm_confluence/pages/viewpage.action?pageId=3087537'),
 'AIRUHF':('EUROCONTROL – UHF for air traffic control','https://www.eurocontrol.int/initiative/ultra-high-frequency-air-traffic-control'),
 'AIRVDL':('EUROCONTROL – VDL Mode 2 network status','https://ext.eurocontrol.int/WikiLink/index.php/Network_Status'),
 'AIRSAFE':('ICAO – CNS frequency assignment reference','https://www.icao.int/grepecas/carsam-ranp/tabla-cns-ii-carsam-7'),
 'FAANAV':('FAA – Aeronautical Information Manual, navigation aids','https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap1_section_1.html'),
 'FAAILS':('FAA – Instrument Landing System','https://www.faa.gov/about/office_org/headquarters_offices/ato/service_units/techops/navservices/gbng/ils'),
 'FAADME':('FAA – Distance Measuring Equipment','https://www.faa.gov/about/office_org/headquarters_offices/ato/service_units/techops/navservices/gbng/lpdme'),
 'MODES1090':('EUROCONTROL – Mode S 1030/1090 MHz spectrum use','https://www.eurocontrol.int/publication/eurocontrol-guid-200-eurocontrol-guidelines-mode-s-interrogation-configuration-reduce'),
 'MARVHF':('USCG NAVCEN – international VHF marine channel table','https://www.navcen.uscg.gov/international-vhf-marine-radio-channels-freq'),
 'MARHF':('USCG NAVCEN – international GMDSS DSC and radiotelephone channels','https://www.navcen.uscg.gov/simplex'),
 'NAVTEX':('USCG NAVCEN – NAVTEX maritime safety broadcasts','https://navcen.uscg.gov/navtex-maritime-safety-broadcasts'),
 'AIS2026':('ITU-R M.1371-6 (02/2026) – AIS technical characteristics','https://www.itu.int/epublications/fr/publication/recommendation-itu-r-m-1371-6-02-2026-technical-characteristics-for-vhf-automatic-identification-system-using-time-division-multiple-access-in-the-maritime-mobile-se/en'),
 'VDES2026':('ITU-R M.2092-2 (02/2026) – VDES technical characteristics','https://www.itu.int/rec/R-REC-M.2092-2-202602-I/en'),
 'SARSAT':('NOAA SARSAT – 406 MHz beacon FAQ','https://www.sarsat.noaa.gov/faqs/'),
 'PPDR':('CEPT ECC/DEC/(08)05 – digital PPDR harmonisation','https://docdb.cept.org/document/416'),
 'BBPPDR':('CEPT ECC/DEC/(16)02 – broadband PPDR harmonisation','https://docdb.cept.org/document/941'),
 'ALT2026':('CEPT – active ECC recommendations including ECC/REC/(26)02','https://docdb.cept.org/document/category/ECC_Recommendations?status=ACTIVE'),
 'EU112':('European Commission – emergency telephone number 112','https://digital-strategy.ec.europa.eu/en/policies/112'),
}
# Selected international marine VHF rows: no assumption of Romanian local assignment.
# Blank shore field = ship-to-ship only in source table.
VHF_ROWS=[('01',156050000,160650000,'Duplex working reference','FM'),('06',156300000,156300000,'Intership safety','FM'),('11',156550000,156550000,'Port operations reference','FM'),('12',156600000,156600000,'Port operations reference','FM'),('13',156650000,156650000,'Navigation safety / bridge-to-bridge','FM'),('14',156700000,156700000,'Port operations reference','FM'),('16',156800000,156800000,'Distress, safety and calling','FM'),('18',156900000,161500000,'Duplex working reference','FM'),('70',156525000,156525000,'Digital selective calling; no voice','DSC'),('71',156575000,156575000,'Port operations reference','FM'),('72',156625000,None,'Intership working reference','FM'),('73',156675000,156675000,'Intership / port working reference','FM'),('74',156725000,156725000,'Port operations reference','FM'),('77',156875000,None,'Intership working reference','FM'),('78',156925000,161525000,'Duplex working reference','FM')]
# Standard GMDSS references, not an assurance of a coast station watch.
HF_ROWS=[(2187500,2182000),(4207500,4125000),(6312000,6215000),(8414500,8291000),(12577000,12290000),(16804500,16420000)]
NAV_ROWS=[(490000,'Additional national-language service'),(518000,'International English-language service'),(4209500,'Additional HF service')]
GROUPS=('Aviation','Maritime','Military & government','Emergency & safety')

def expand_services(D,S,add,hz):
 S.update(SOURCES)
 by={d['id']:d for d in D}
 def revise(ident,source,locator,**kwargs):
  d=by[ident];d.update(kwargs);d['sources']=source.split();d['source_locator']=locator
 def new(ident,title,a,b,category,desc,src,locator,mode,detail,related=(),scope='International reference / national rules apply',status='Technical reference',table=None):
  add(ident,title,a,b,category,desc,src,scope=scope,status=status,mode=mode,details=detail,related=list(related),table=table)
  D[-1]['source_locator']=locator
  D[-1]['service_review']='2026-12-05; public reference, not current local assignment'
 maritime='International channel reference; local maritime and inland-waterway rules differ. Consult the competent administration and current ship/coast station licence. Never send test distress traffic.'
 air='Aviation safety service, not a licence-exempt band. Assigned frequencies and channel designators must be taken from current aeronautical publications. Do not transmit with general-purpose radio equipment.'
 revise('airband','AIRAIXM AIR833','AIXM radio channel; EUROCONTROL VCS support',scope='ICAO / European reference',status='Technical allocation reference',modes='AM, VDL',description='Aeronautical communications allocation context; not a continuous voice channel grid.',details='117.975–137 MHz is the band reference, not a list of assignable voice carriers. European 8.33 kHz channel names are not necessarily carrier frequencies. Some upper channels carry data. '+air,related=['air-guard','air-sar','air-vdl'])
 revise('vor','FAANAV FAAILS','FAA AIM Chapter 1 section 1; ILS technical overview',title='VOR / ILS navigation context',scope='International technical reference',status='Technical overview',details='VOR and localizer share portions of the lower VHF navigation band. The catalogue span is a broad context, not a continuous VOR channel grid. '+air,related=['air-vor','air-ils-localizer','air-ils-glideslope'])
 revise('marine-vhf','MARVHF VDES2026','International channel table; ITU-R M.2092-2',description='International maritime VHF channel context, including voice, DSC and data.',details=maritime+' Individual references distinguish ship and coast carriers; the broad span is not a continuous set of channels.',related=['marine-ch16','marine-ch70','ais','vdes'])
 revise('navtex','NAVTEX','NAVCEN NAVTEX broadcast frequencies',description='MF NAVTEX frequency context; additional HF service at 4209.5 kHz.',details='NAVTEX distributes safety text rather than voice. The two MF frequencies are discrete, not a continuous allocation.',related=['navtex-490','navtex-518','navtex-4209'])
 revise('marine-hf','MARHF','NAVCEN GMDSS DSC and radiotelephone table',description='Broad MF/HF maritime communication context; only selected exact channels are indexed here.',details='Voice and digital selective calling use distinct frequencies. Published HF USB voice values are carrier references, not occupied-band edges. '+maritime,related=['gmdss-dsc-0','gmdss-voice-0'])
 revise('ais','AIS2026','ITU-R M.1371-6 (02/2026), PH.AIS1 and PH.AIS2',description='Two standard maritime AIS channel centres, not an exclusive continuous band.',details='AIS uses timed digital bursts on VHF, generally GMSK and 25 kHz channels. See the separate centre-frequency records.',related=['ais-1','ais-2','vdes'])
 revise('military-air','AIRUHF','EUROCONTROL UHF for ATC – public tuning range',description='Public civil/state aircraft ATC tuning-range context, not exclusive military spectrum.',details='The 225–400 MHz infrastructure tuning range supports authorized civil/state air traffic communications. Actual service allocations vary within it. No operational military channels, deployment, tactical or monitoring information is included.',scope='European public technical context',status='Public tuning range')
 revise('beacons','SARSAT','NOAA SARSAT FAQ: beacon frequency band',description='406 MHz satellite-aided distress beacons.',details='ELT, EPIRB and PLB are distinct beacon classes. Registration and approved self-test procedures matter; never radiate a false distress alert.',scope='International reference',status='Safety system reference')
 revise('dme','FAADME','FAA DME technical description',description='Aeronautical distance measuring system tuning band.',details='DME determines slant range by measuring a pulse exchange with a ground transponder. The range is shared with other aeronautical systems. '+air,scope='International technical reference',status='Technical tuning range')
 revise('adsb','MODES1090','EUROCONTROL GUID-200 1030/1090 MHz RF usage',description='1090 MHz extended-squitter surveillance reference.',details='Aircraft broadcast digital surveillance information on the 1090 MHz extended-squitter link; not every transmission at 1090 MHz is ADS-B. '+air,scope='International technical reference',status='System centre frequency')
 revise('altimeter','ALT2026','ECC/REC/(26)02, updated 9 October 2026, title and scope',description='Radio altimeter spectrum and coexistence context.',details='Radio altimeters estimate height above the reflecting surface. Adjacent-band coexistence is safety-critical; the CEPT recommendation addresses protection from 3.8–4.2 GHz broadband deployments. '+air,scope='CEPT technical reference',status='Safety system band')
 for ident,title,a,b,src,loc,mode,desc in [
 ('air-vor','VOR navigation channels',108,117.95,'FAANAV','FAA AIM 1-1, VOR','Navigation signal','Ground navigation references provide azimuth; only designated channel centres are used.'),
 ('air-ils-localizer','ILS localizer',108.1,111.95,'FAAILS','FAA ILS, LOC','Navigation signal','Lateral approach guidance; selected channels in this span, not every frequency.'),
 ('air-ils-glideslope','ILS glide slope',329.15,335,'FAAILS','FAA ILS, GS','Navigation signal','Vertical approach guidance; paired with a localizer channel, not an independent continuous channel grid.'),
 ('air-guard','Aeronautical emergency reference',121.5,121.5,'AIRSAFE','ICAO CNS reference, emergency frequency','AM','International aeronautical emergency centre frequency.'),
 ('air-sar','Aeronautical SAR auxiliary',123.1,123.1,'AIRSAFE','ICAO CNS reference, auxiliary SAR','AM','Auxiliary search-and-rescue reference; not a public calling channel.'),
 ('air-vdl','European VDL data link context',136.7,136.975,'AIR833','EUROCONTROL VCS support, VDL extension','Digital data','Selected upper VHF data-link range, not a voice allocation or exhaustive data plan.'),
 ('air-vdl-csc','VDL Mode 2 common signalling channel',136.975,136.975,'AIRVDL','Network status, CSC','Digital data','Reference centre for VDL Mode 2 common signalling.'),
 ('air-mode-s-interrogation','Mode S / SSR interrogation reference',1030,1030,'MODES1090','EUROCONTROL GUID-200','Pulse digital','Public aeronautical surveillance system centre frequency.')]:
  new(ident,title,a,b,'Aviation',desc,src,loc,mode,air,('airband',),status='Selected system frequency / span')
 # A channel directory indexes BOTH duplex legs separately, avoiding fictitious continuous ranges.
 for ch,ship,shore,use,mode in VHF_ROWS:
  ident='marine-ch'+ch
  for role,f in [('ship',ship)]+([('coast',shore)] if shore is not None and shore!=ship else []):
   suffix='' if role=='ship' else '-coast'; direction='Ship carrier' if shore!=ship else 'Shared ship/coast carrier'
   if role=='coast':direction='Coast carrier'
   if shore is None:direction='Ship-to-ship carrier'
   related=['marine-vhf']+([ident+'-coast'] if role=='ship' and shore is not None and shore!=ship else [ident] if role=='coast' else [])
   new(ident+suffix,'Marine VHF channel '+ch+(' · coast' if role=='coast' else ''),f/1e6,f/1e6,'Maritime',use,'MARVHF','International table, channel '+ch,mode,direction+'. '+maritime,related,status='International channel centre',table=[dict(title='Channel carriers',columns=['Channel','Ship MHz','Coast MHz','Use'],rows=[[ch,ship/1e6,shore/1e6 if shore is not None else 'Not listed',use]])])
 for i,(dsc,voice) in enumerate(HF_ROWS):
  for typ,f,mode in [('dsc',dsc,'DSC'),('voice',voice,'USB')]:
   other='voice' if typ=='dsc' else 'dsc';new(f'gmdss-{typ}-{i}',f'GMDSS {typ.upper()} · {f/1000:g} kHz',f/1e6,f/1e6,'Maritime','International distress and safety frequency reference.','MARHF','GMDSS DSC & radiotelephone channels, '+str(f/1000)+' kHz',mode,maritime+' Voice frequencies are USB carrier references. Watchkeeping varies by coast authority.',('marine-hf',f'gmdss-{other}-{i}'),status='International distress reference')
 for ident,(f,use) in zip(['navtex-490','navtex-518','navtex-4209'],NAV_ROWS):
  new(ident,f'NAVTEX {f/1000:g} kHz',f/1e6,f/1e6,'Maritime',use,'NAVTEX','NAVCEN NAVTEX frequency list','NBDP / FEC','Maritime safety text broadcast; station schedules and reception availability vary.',('navtex',),status='Broadcast centre')
 for i,f in enumerate([161.975,162.025],1):
  new(f'ais-{i}',f'AIS {i}',f,f,'Maritime','Standard AIS carrier centre.','AIS2026','ITU-R M.1371-6, PH.AIS'+str(i),'GMSK / TDMA','Digital maritime identification and safety information; 25 kHz channel reference. '+maritime,('ais','vdes'),status='International channel centre')
 new('vdes','VHF Data Exchange System (VDES)',156.025,162.025,'Maritime','Maritime digital communications family.','VDES2026','ITU-R M.2092-2 (02/2026), scope','Digital data','VDES combines VDE, application-specific messages and AIS. Uses selected Appendix 18 channels; not an exclusive allocation of the whole span.',('ais','marine-vhf'))
 new('ppdr-context','Digital PPDR harmonisation context',380,470,'Emergency & safety','European public protection and disaster relief regulatory scope.','PPDR','ECC/DEC/(08)05, title and scope','Digital land mobile','A harmonisation scope, not a continuous assignment or an inventory of police or emergency channels. Network access is restricted; in Romania use 112 for public emergency calls.',(),scope='CEPT reference / national rules apply',status='Harmonisation scope')
 # Broader BB-PPDR ranges, explicitly not assignment or tuning advice.
 for ident,a,b in [('bbppdr-400',400,470),('bbppdr-700',698,791)]:
  new(ident,'Broadband PPDR · '+('400 MHz context' if a==400 else '700 MHz context'),a,b,'Emergency & safety','Broad contextual frequency envelope; national deployments use selected subbands.','BBPPDR','ECC/DEC/(16)02, public harmonisation scope','Broadband digital','Not an exact allocation, a paired channel plan or a claim of Romanian implementation. Public emergency access in Romania is via 112.',('ppdr-context',),scope='CEPT context / national rules apply',status='Broad contextual envelope')
