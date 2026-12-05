"""LoRa catalogue additions; frequency entries are distinct from engineering articles."""
SOURCES = {
 'SX1262': ('Semtech – SX1262 product and current datasheet directory','https://www.semtech.com/products/wireless-rf/lora-connect/sx1262'),
 'SX126X2017': ('Semtech SX1261/2 Rev 1.1 – §6.1.4 and §6.1.5, p. 41 (archived mirror)','https://static.datasheets.com/doc/16378093-semtech-sx1262imltrt-ds.pdf#page=41'),
 'SX1276': ('Semtech – SX1276 product and datasheet','https://www.semtech.com/products/wireless-rf/lora-connect/sx1276'),
 'SEMTECHPORT': ('Semtech – LoRa Connect product family','https://www.semtech.com/products/wireless-rf/lora-connect'),
 'SEMTECHFAQ': ('Semtech – LoRa engineering FAQ','https://www.semtech.com/design-support/faq/faq-lora'),
 'LR1121': ('Semtech – LR1121 multiband radio','https://www.semtech.com/products/wireless-rf/lora-connect/lr1121'),
 'MCFAQ': ('MeshCore documentation – FAQ','https://docs.meshcore.io/faq/'),
 'MCPACKET': ('MeshCore documentation – v1 packet format','https://docs.meshcore.io/packet_format/'),
 'MCPAYLOAD': ('MeshCore documentation – payload format','https://docs.meshcore.io/payloads/'),
 'MCCLI': ('MeshCore documentation – CLI commands','https://docs.meshcore.io/cli_commands/'),
 'MTSET': ('Meshtastic – radio settings, regional presets','https://meshtastic.org/docs/overview/radio-settings/'),
 'MTROUTE': ('Meshtastic – mesh algorithm','https://meshtastic.org/docs/overview/mesh-algo/'),
 'RNSIF': ('Reticulum manual – interfaces','https://reticulum.network/manual/interfaces.html'),
 'RNSPROTO': ('Reticulum manual – network operation','https://reticulum.network/manual/understanding.html'),
 'RP002105': ('LoRa Alliance – RP002-1.0.5 regional parameters','https://resources.lora-alliance.org/home/rp002-1-0-5-lorawan-regional-parameters'),
 'RP002TABLE': ('LoRa Alliance RP002-1.0.5 – table 3, EU433 and EU868 default centres','https://read.uberflip.com/i/1540208-rp002-1-0-5-lorawan-regional-parameters/24'),
 'RP002EU': ('LoRa Alliance RP002-1.0.5 – table 8, EU868 default channels','https://read.uberflip.com/i/1540208-rp002-1-0-5-lorawan-regional-parameters/32'),
 'ROSRD24': ('ANCOM – RO-IR SRD-01, edition 5/2025, annex 24 (source excerpt only)','https://www.ancom.ro/uploads/links_files/RO_IR_SRD_01_Dispozitive_radio_de_proximitate_cu_raza_mica_de_actiune_nespecifice_ro_2025.pdf#page=43'),
}
# Nominal example settings, not mandated presets or authorization. All frequencies integer Hz.
PROFILES = [
 dict(id='mc-ro',name='MeshCore Romania · EU/UK Narrow',hz=869618000,bw=62500,sf=8,cr=8,source='MESH',band='meshcore',note='Community recommendation; not an app default guarantee.'),
 dict(id='mt-eu',name='Meshtastic EU_868 · Long Fast',hz=869525000,bw=250000,sf=11,cr=5,source='MTSET',band='meshtastic',note='Documented factory profile reference; verify firmware.'),
 dict(id='mt-433',name='Meshtastic EU_433 · Long Fast',hz=433875000,bw=250000,sf=11,cr=5,source='MTSET',band='meshtastic433',note='SRD equipment restrictions still apply.'),
]
CHIPS = [
 ('SX1261','150–960 MHz','+15 dBm','SF5–12','SPI commands','SX1262','Sub-GHz; lower PA ceiling than SX1262.'),
 ('SX1262','150–960 MHz','+22 dBm','SF5–12','SPI commands','SX1262','Sub-GHz; board PA may have a different ceiling.'),
 ('SX1276','137–1020 MHz','Up to +20 dBm','SF6–12*','SPI registers','SX1276','SF6 has special packet settings; do not reuse SX126x timing.'),
 ('SX1280','2400–2500 MHz','+12.5 dBm','SF5–12','SPI commands','SEMTECHPORT','2.4 GHz LoRa, FLRC and ranging capability.'),
 ('LR1121','Sub-GHz, 2.4 GHz, satellite bands','Band-dependent','Mode-dependent','SPI commands','LR1121','Multi-band transceiver; front-end and RF mode matter.'),
]

def expand_lora(D,S,add,hz):
 S.update(SOURCES)
 by={d['id']:d for d in D}
 for ident,keys,locator in [
 ('meshcore',['MCFAQ','MCPACKET','ROSRD24'],'MeshCore Romania settings, companion/repeater sections; ANCOM annex excerpt only'),
 ('meshtastic',['MTSET','MTROUTE'],'Meshtastic radio settings, Europe / 868 MHz and preset table'),
 ('meshtastic433',['MTSET'],'Meshtastic radio settings, Europe / 433 MHz and preset table'),
 ('lorawan',['RP002105','RP002TABLE','RP002EU'],'RP002-1.0.5 tables 3 and 8; full spec not audited'),
 ('srd-869-highpower',['ROSRD24'],'EU 2025/105 annex row 54; ANCOM annex 24 frequency excerpt (full national conditions not verified)')]:
  by[ident]['sources']=list(dict.fromkeys(by[ident]['sources']+keys));by[ident]['source_locator']=locator
 by['meshcore']['details']+=' The ±31.25 kHz arithmetic is an ideal nominal span, not a measured occupied bandwidth. Include oscillator uncertainty and emission masks; the small upper-edge margin is not proof of conformity.'
 # Individual channel centres; not allocations or a complete network channel plan.
 for region, channels in [('EU868',[(868.1,'Default uplink / join'),(868.3,'Default uplink / join'),(868.5,'Default uplink / join'),(869.525,'Default RX2, DR0')]),('EU433',[(433.175,'Default uplink / join'),(433.375,'Default uplink / join'),(433.575,'Default uplink / join'),(434.665,'Default RX2, DR0')])]:
  for f,role in channels:
   ident='lorawan-ref-'+str(hz(f));add(ident,f'LoRaWAN {region} · {f:g} MHz',f,f,'LoRa & IoT',role+' channel reference.','RP002105 RP002TABLE'+(' RP002EU' if region=='EU868' else '')+' EU2025',scope='EU regional profile / network-dependent',status='Protocol channel reference',mode='LoRa, CSS',details='Reference centre, not exclusive spectrum. A network may configure additional channels and receive-window parameters. Use the applicable regional-parameter version and national rules.',related=['lorawan','eu868' if region=='EU868' else 'lora433']);D[-1]['source_locator']='RP002-1.0.5 table 3; table 8 for EU868 uplink'
 add('lora-24ghz','2.4 GHz LoRa technology',2400,2483.5,'LoRa & IoT','LoRa-capable transceivers can support 2.4 GHz; distinct from sub-GHz profiles.','SEMTECHPORT LR1121 EU2025',scope='EU ISM band context / verify interface',status='Technology range, not authorization',mode='LoRa, CSS',details='SX1280 and LR1121 support 2.4 GHz modes. Nominal chip tuning limits are not the permitted band edges. Select the applicable equipment category and verify power, spectral density and emissions independently. Sub-GHz LoRa settings are not directly portable.',related=['eu868']);D[-1]['source_locator']='Semtech product family and LR1121 descriptions; EU SRD context only'
