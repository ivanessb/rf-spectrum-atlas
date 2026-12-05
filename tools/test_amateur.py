import unittest,json
from amateur import legal_rows,channels,ROOT
class AmateurTests(unittest.TestCase):
 def test_table(self):
  rows=legal_rows(); self.assertEqual(len(rows),43);self.assertEqual([r['row'] for r in rows],list(range(1,44)));self.assertTrue(all(a['high']<=b['low'] for a,b in zip(rows,rows[1:])))
 def test_70cm(self):
  rows=[r for r in legal_rows() if r['band']=='70cm'];self.assertEqual(rows[0]['low'],431200000);self.assertEqual(rows[-1]['high'],440000000);self.assertTrue(all(r['power']==[200,100,50,30] for r in rows))
 def test_radiated_metric(self):
  self.assertEqual([r['row'] for r in legal_rows() if r['metric']=='ERP'],[1,2])
 def test_special(self):
  rows=legal_rows();self.assertIn('Individual authorization',rows[6]['note']);self.assertIn('Individual authorization',rows[17]['note']);self.assertIn('RNSS',rows[24]['note']);self.assertIn('432–432.3',rows[20]['note'])
 def test_grid(self):
  p=channels();self.assertEqual(len(p),len({(r['band'],r['profile'],r['rx']) for r in p}));self.assertTrue(all(r['tx']-r['rx']==r['offset'] for r in p));
  for r in p:
   bounds=[v for v in legal_rows() if v['band']==r['band']];lo=min(v['low'] for v in bounds);hi=max(v['high'] for v in bounds);self.assertTrue(lo<r['rx']<hi and lo<r['tx']<hi,r)
 def test_direction(self):
  r=next(r for r in channels() if r['channel']=='RV48');self.assertEqual((r['rx'],r['tx']),(145600000,145000000))
  r=next(r for r in channels() if r['profile']=='28 MHz');self.assertEqual(r['offset'],28000000)
 def test_export_matches(self):
  data=json.loads((ROOT/'assets/amateur-data.json').read_text());self.assertEqual(data['legal_rows'],legal_rows());self.assertEqual(data['repeater_grid'],channels())
 def test_catalogue(self):
  data=json.loads((ROOT/'assets/data.json').read_text());by={d['id']:d for d in data['entries']};self.assertNotIn('legal_rows',by['9cm']);self.assertTrue(all(by[r['band']]['low']<=r['low']<r['high']<=by[r['band']]['high'] for r in legal_rows()))
if __name__=='__main__':unittest.main()
