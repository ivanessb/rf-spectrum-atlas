import json,unittest,csv
from pathlib import Path
from services import VHF_ROWS,HF_ROWS,NAV_ROWS,SOURCES,GROUPS
ROOT=Path(__file__).resolve().parents[1]
class ServiceTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.data=json.loads((ROOT/'assets/data.json').read_text());cls.by={d['id']:d for d in cls.data['entries']};cls.export=json.loads((ROOT/'assets/marine-channels.json').read_text())
 def test_vhf_ship_and_coast(self):
  for ch,ship,coast,use,mode in VHF_ROWS:
   ident='marine-ch'+ch;self.assertEqual(self.by[ident]['low'],ship);self.assertEqual(self.by[ident]['high'],ship)
   if coast is not None and coast!=ship:self.assertEqual(self.by[ident+'-coast']['low'],coast);self.assertIn(ident+'-coast',self.by[ident]['related'])
   else:self.assertNotIn(ident+'-coast',self.by)
 def test_distress_separation(self):
  self.assertEqual(self.by['marine-ch16']['low'],156800000);self.assertEqual(self.by['marine-ch70']['low'],156525000);self.assertEqual(self.by['marine-ch70']['modes'],'DSC')
  for i,(dsc,voice) in enumerate(HF_ROWS):
   self.assertEqual(self.by[f'gmdss-dsc-{i}']['low'],dsc);self.assertEqual(self.by[f'gmdss-voice-{i}']['low'],voice);self.assertNotEqual(dsc,voice)
 def test_navtex(self):
  self.assertEqual([self.by[x]['low'] for x in ('navtex-490','navtex-518','navtex-4209')],[x[0] for x in NAV_ROWS])
 def test_ais(self):
  self.assertEqual([self.by[x]['low'] for x in ('ais-1','ais-2')],[161975000,162025000])
 def test_aviation(self):
  self.assertEqual(self.by['air-guard']['low'],121500000);self.assertEqual(self.by['air-ils-localizer']['high'],111950000);self.assertEqual(self.by['air-ils-glideslope']['low'],329150000);self.assertEqual(self.by['air-mode-s-interrogation']['low'],1030000000)
 def test_context_labels(self):
  self.assertEqual(self.by['military-air']['status'],'Public tuning range');self.assertEqual(self.by['ppdr-context']['status'],'Harmonisation scope');self.assertTrue(all('envelope' in self.by[x]['status'] for x in ('bbppdr-400','bbppdr-700')))
 def test_export_matches(self):
  self.assertEqual([(r['channel'],r['ship_hz'],r['coast_hz'],r['use'],r['mode']) for r in self.export['vhf']],VHF_ROWS)
  self.assertEqual([(r['dsc_hz'],r['voice_carrier_hz']) for r in self.export['gmdss']],HF_ROWS)
  with (ROOT/'assets/marine-channels.csv').open() as f:self.assertEqual(len(list(csv.DictReader(f))),len(VHF_ROWS))
 def test_sources_and_old_records(self):
  self.assertTrue(all(s in self.data['sources'] for s in SOURCES));self.assertEqual(len(self.by),221)
  self.assertTrue(all(d['source_locator'] for d in self.by.values() if d['category'] in GROUPS))
if __name__=='__main__':unittest.main()
