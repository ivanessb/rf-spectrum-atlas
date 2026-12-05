import unittest, tempfile, json, re
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from release import ROOT,stage,pages,prepare
class ReleaseTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.dest=Path(cls.tmp.name)/'site';stage(cls.dest,'https://example.invalid/rf-spectrum-atlas/')
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def test_all_pages(self):self.assertEqual(len(pages(self.dest)),322)
 def test_metadata(self):
  for p in pages(self.dest):
   s=p.read_text();self.assertEqual(s.count('name="description"'),1,p);self.assertEqual(s.count('rel="canonical"'),1,p);self.assertIn('id="main-content"',s);self.assertIn('Skip to content',s);self.assertIn('Main navigation',s)
 def test_sitemap(self):
  loc=[x.text for x in ET.parse(self.dest/'sitemap.xml').iter() if x.tag.endswith('}loc')];self.assertEqual(len(loc),322);self.assertEqual(len(set(loc)),322);self.assertIn('https://example.invalid/rf-spectrum-atlas/',loc);self.assertTrue(all(x.startswith('https://example.invalid/rf-spectrum-atlas/') for x in loc))
 def test_index(self):
  s=(self.dest/'assets/search-index.js').read_text();rows=json.loads(s.removeprefix('window.ATLAS_SEARCH=').rstrip(';\n'));self.assertEqual(len(rows),321);self.assertTrue(all((self.dest/r['path']).is_file() for r in rows))
 def test_cache_manifest(self):
  s=(self.dest/'sw.js').read_text();files=json.loads(re.search(r'const files=(.*?);',s).group(1));self.assertEqual(len(files),len(set(files)));self.assertTrue(all((self.dest/f).is_file() for f in files));self.assertIn('search.html',files);self.assertIn('assets/search-index.js',files)
 def test_no_private_build_artifacts(self):
  for p in ('tools','data','README.md','.github','sw-template.js'):self.assertFalse((self.dest/p).exists(),p)
 def test_idempotence(self):
  paths=[*pages(self.dest),self.dest/'sw.js',self.dest/'assets/search-index.js',self.dest/'sitemap.xml']
  before={p:p.read_bytes() for p in paths};prepare(self.dest,'https://example.invalid/rf-spectrum-atlas/');self.assertEqual(before,{p:p.read_bytes() for p in paths})
 def test_worker_template_changes_cache_version(self):
  with tempfile.TemporaryDirectory() as tmp:
   site=Path(tmp)/'site';stage(site,'https://example.invalid/rf-spectrum-atlas/')
   def version():return re.search(r"version=prefix\+'([0-9a-f]+)'",(site/'sw.js').read_text()).group(1)
   before=version();(site/'sw-template.js').write_text((ROOT/'sw-template.js').read_text()+'\n// test-only edit\n');prepare(site,'https://example.invalid/rf-spectrum-atlas/');self.assertNotEqual(before,version())
 def test_no_staging_inside_source_tree(self):
  with self.assertRaises(ValueError):stage(ROOT/'__must_not_create__','https://example.invalid/')
  self.assertFalse((ROOT/'__must_not_create__').exists())
 def test_brand_asset(self):
  manifest=json.loads((self.dest/'manifest.webmanifest').read_text());self.assertTrue(any(x['src']=='assets/atlas-mark.svg' and x['type']=='image/svg+xml' for x in manifest['icons']))
  self.assertTrue((self.dest/'assets/atlas-mark.svg').is_file());self.assertIn('assets/atlas-mark.svg',(self.dest/'sw.js').read_text())
 def test_static_accessibility_basics(self):
  class Audit(HTMLParser):
   def __init__(self):super().__init__();self.ids=set();self.h1=0;self.duplicates=[];self.missing_alt=0
   def handle_starttag(self,tag,attrs):
    a=dict(attrs)
    if tag=='h1':self.h1+=1
    if tag=='img' and 'alt' not in a:self.missing_alt+=1
    if 'id' in a:
     if a['id'] in self.ids:self.duplicates.append(a['id'])
     self.ids.add(a['id'])
  for p in pages(self.dest):
   parser=Audit();parser.feed(p.read_text());self.assertEqual(parser.h1,1,p);self.assertFalse(parser.duplicates,p);self.assertFalse(parser.missing_alt,p)
 def test_public_crawlable_directory(self):
  class Directory(HTMLParser):
   def __init__(self):super().__init__();self.links=[]
   def handle_starttag(self,tag,attrs):
    if tag=='a':self.links.append(dict(attrs).get('href'))
  page=(self.dest/'index.html').read_text()
  directory=page.split('<!-- seo:directory -->')[1].split('<!-- /seo:directory -->')[0]
  parser=Directory();parser.feed(directory)
  expected={p.relative_to(self.dest).as_posix() for p in pages(self.dest)}-{'index.html','search.html'}
  self.assertEqual(len(parser.links),len(expected))
  self.assertEqual(set(parser.links),expected)
  self.assertIn('href="bands/2m.html"',directory)
 def test_public_seo_metadata(self):
  base='https://example.invalid/rf-spectrum-atlas/'
  for p in pages(self.dest):
   rel=p.relative_to(self.dest).as_posix()
   s=p.read_text()
   self.assertIn('<meta name="robots" content="index, follow">',s,p)
   self.assertIn('<link rel="canonical" href="'+base+('' if rel=='index.html' else rel)+'">',s,p)
  self.assertIn('<title>RF Spectrum Atlas – Radio Frequency Bands, 20 kHz to 100 GHz</title>',(self.dest/'index.html').read_text())
  self.assertIn('<title>2 m (144 MHz – 146 MHz) | RF Spectrum Atlas</title>',(self.dest/'bands/2m.html').read_text())
  self.assertIn('Sitemap: '+base+'sitemap.xml',(self.dest/'robots.txt').read_text())
 def test_preview_coverage_notice(self):
  page=(self.dest/'index.html').read_text();self.assertIn('Preview release · curated data, not a complete allocation register.',page);self.assertEqual(page.count('<!-- release:coverage -->'),1)

if __name__=='__main__':unittest.main()
