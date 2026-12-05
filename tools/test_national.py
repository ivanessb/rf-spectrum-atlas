import csv, json, tempfile, unittest
from pathlib import Path
from national import ROOT,load,gaps,FIELDS,MIN,MAX
class NationalTests(unittest.TestCase):
 def setUp(self):
  self.sources=json.loads((ROOT/'data/national_sources.json').read_text())
  self.rows=load(ROOT/'data/national.csv',self.sources)
 def reject(self,mutator):
  rows=[r.copy() for r in self.rows];mutator(rows)
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'test.csv'
   with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
   with self.assertRaises(ValueError):load(p,self.sources)
 def test_counts(self):self.assertEqual(sum(r['kind']=='allocation' for r in self.rows),4)
 def test_gaps(self):self.assertEqual(gaps(self.rows),[[70000,3600000000],[3800000000,MAX]])
 def test_overlap(self):self.reject(lambda r:r[1].update(low_hz=20000))
 def test_duplicate(self):self.reject(lambda r:r[1].update(id=r[0]['id']))
 def test_missing_source(self):self.reject(lambda r:r[0].update(source='NONE'))
 def test_fractional(self):self.reject(lambda r:r[0].update(low_hz='19950.5'))
 def test_missing_locator(self):self.reject(lambda r:r[0].update(locator=''))
 def test_priority_on_application(self):self.reject(lambda r:next(x for x in r if x['kind']=='application').update(primary='Fixed'))
 def test_amendment(self):
  a,b=[r for r in self.rows if r['source']=='AMEND'];self.assertEqual((a['high_hz'],b['low_hz'],a['use'],b['use']),(3760000000,3760000000,'NG','G'))
if __name__=='__main__':unittest.main()
