from pathlib import Path
from html.parser import HTMLParser
import json
from urllib.parse import urlsplit, unquote
root=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  for key,val in attrs:
   if key in ('href','src') and val and not val.startswith(('http://','https://','#','mailto:')):self.links.append(val)
data=json.loads((root/'assets/data.json').read_text());entries=data['entries'];ids={d['id'] for d in entries};assert len(ids)==len(entries)
for d in entries:
 assert isinstance(d['low'],int) and isinstance(d['high'],int) and 20000<=d['low']<=d['high']<=10**11
 assert d['category'] in data['categories'] and all(s in data['sources'] for s in d['sources'])
 assert (root/'bands'/f"{d['id']}.html").exists()
regions=sorted((d for d in entries if d['category']=='Spectrum overview'),key=lambda d:d['low']);assert regions[0]['low']==20000 and regions[-1]['high']==10**11 and all(a['high']==b['low'] for a,b in zip(regions,regions[1:]))
for page in root.rglob('*.html'):
 parser=Links();parser.feed(page.read_text());assert all((page.parent/unquote(urlsplit(l).path)).exists() for l in parser.links),page
print(f'Validated {len(entries)} entries, source references, complete physical range, and local HTML links.')
for d in entries:
 for s in d.get('segments',[]):
  assert isinstance(s['low'],int) and isinstance(s['high'],int) and d['low']<=s['low']<=s['high']<=d['high'],(d['id'],s)
 assert d.get('source_locator'),d['id']
for ident in ('srd-869-highpower','srd-433-duty'):
 d=next(x for x in entries if x['id']==ident);assert 'EU2025' in d['sources'] and isinstance(d['power_mw_erp'],int)
print('Segment boundaries and evidence locators validated.')
