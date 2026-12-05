"""Idempotent release postprocessor and static hosting package (stdlib only)."""
from pathlib import Path
from html.parser import HTMLParser
from html import escape, unescape
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import argparse, re, json, hashlib, shutil, unicodedata
ROOT=Path(__file__).resolve().parents[1]
VERSION='1.0-rc.1'
NAV=[('index.html','Explorer'),('search.html','Global search'),('amateur.html','Amateur'),('national.html','National table'),('services.html','Services'),('lora.html','LoRa & mesh'),('calculators.html','RF tools'),('sdr.html','SDR signals'),('sources.html','Sources')]
DIRS={'bands':'Frequency bands','allocations':'National allocation','modes':'Operating modes','lora':'LoRa engineering','tools-rf':'RF calculators','signals':'SDR signals'}
class Content(HTMLParser):
 def __init__(self):super().__init__();self.main=False;self.skip=0;self.title=False;self.t=[];self.body=[];self.paragraph=None;self.paragraphs=[]
 def handle_starttag(self,tag,attrs):
  if tag=='main':self.main=True
  if tag=='title':self.title=True
  if tag=='p' and self.main:self.paragraph=[]
  if tag in ('script','style'):self.skip+=1
 def handle_endtag(self,tag):
  if tag=='main':self.main=False
  if tag=='p' and self.paragraph is not None:
   self.paragraphs.append(' '.join(self.paragraph));self.paragraph=None
  if tag=='title':self.title=False
  if tag in ('script','style'):self.skip=max(0,self.skip-1)
 def handle_data(self,data):
  if self.title:self.t.append(data)
  if self.main and not self.skip and data.strip():
   self.body.append(data.strip())
   if self.paragraph is not None:self.paragraph.append(data.strip())
def norm(s):return re.sub(r'[^\w.]+',' ',''.join(c for c in unicodedata.normalize('NFKD',s).lower() if not unicodedata.combining(c))).replace('_',' ').strip()
def clean(s):return ' '.join(s.split())
def pages(root):return sorted(p for p in root.rglob('*.html') if not any(x.startswith('.') or x in ('dist','tools') for x in p.relative_to(root).parts))
def prepare(root,base=None):
 data=json.loads((root/'assets/data.json').read_text());bands={x['id']:x for x in data['entries']};rows=[]
 for p in pages(root):
  rel=p.relative_to(root).as_posix();prefix='../' if p.parent!=root else './';s=p.read_text();s=re.sub(r'<!-- release:head -->.*?<!-- /release:head -->','',s,flags=re.S);s=re.sub(r'<!-- release:body -->.*?<!-- /release:body -->','',s,flags=re.S);s=re.sub(r'<a class="skip-link".*?</a>','',s,count=1);s=re.sub(r'<main(?: id="main-content" tabindex="-1")?>','<main id="main-content" tabindex="-1">',s,count=1);s=s.replace('<body>','<body><a class="skip-link" href="#main-content">Skip to content</a>',1)
  nav='<nav aria-label="Main navigation">'+''.join(f'<a href="{prefix}{path}"'+(' class="global-nav"' if path=='search.html' else '')+(' aria-current="page"' if rel==path else '')+'>'+escape(label)+'</a>' for path,label in NAV)+'<button id="theme" aria-label="Toggle color theme">◐</button></nav>'
  s=re.sub(r'<nav(?:[^>]*)>.*?</nav>',lambda _:nav,s,count=1,flags=re.S)
  s=re.sub(r'(RF Spectrum Atlas · (?:Romania / ITU Region 1 · )?)v(?:0\.[0-9]|1\.0-rc\.1)',lambda m:m[1]+'v'+VERSION,s)
  s=re.sub(r'<!-- release:coverage -->.*?<!-- /release:coverage -->','',s,flags=re.S)
  if rel=='index.html':
   notice='<aside class="release-note" aria-label="Data coverage"><strong>Preview release · curated data, not a complete allocation register.</strong> The physical spectrum spans 20 kHz–100 GHz; service records, national assignments and operating plans are incomplete. Check the original regulatory sources before transmitting. <a href="national.html">National coverage</a> · <a href="sources.html">Sources</a>.</aside>'
   s=s.replace('</section><a class="national-link"','</section><!-- release:coverage -->'+notice+'<!-- /release:coverage --><a class="national-link"',1)
  s=s.replace('126 entries</strong>',f'{len(bands)} entries</strong>')
  s=re.sub(r'<!-- seo:directory -->.*?<!-- /seo:directory -->','',s,flags=re.S)
  c=Content();c.feed(s);title=clean(' '.join(c.t)).split(' | RF Spectrum Atlas')[0];title=(bands[p.stem]['title'] if base and p.parent.name=='bands' and p.stem in bands else 'RF Spectrum Atlas | Interactive frequency explorer' if base and rel=='index.html' else title);body=clean(' '.join(c.body));b=bands.get(p.stem) if p.parent.name=='bands' else None
  desc=b['description'] if b else next((clean(t) for t in c.paragraphs if len(clean(t))>=70 and not clean(t).startswith('←')),body[:240] or title)
  desc=clean(desc);meta=escape(desc[:180],quote=True);canonical=(base+('' if rel=='index.html' else rel)) if base else None
  head=f'<!-- release:head --><meta name="description" content="{meta}"><meta name="theme-color" content="#0b1422"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{meta}"><link rel="icon" href="{prefix}assets/icon-192.png"><link rel="manifest" href="{prefix}manifest.webmanifest"><link rel="stylesheet" href="{prefix}assets/site.css">'+(f'<link rel="canonical" href="{escape(canonical,quote=True)}"><meta property="og:url" content="{escape(canonical,quote=True)}">' if canonical else '')+'<!-- /release:head -->'
  if base:
   # Search snippets use frequency context rather than short band names alone.
   def freq(hz):
    scale,unit=next((k,u) for k,u in ((10**9,'GHz'),(10**6,'MHz'),(10**3,'kHz'),(1,'Hz')) if hz>=k)
    return f'{hz/scale:.9f}'.rstrip('0').rstrip('.')+' '+unit
   if rel=='index.html':
    seo_title='RF Spectrum Atlas – Radio Frequency Bands, 20 kHz to 100 GHz'
   elif b:
    span=freq(b['low']) if b['low']==b['high'] else freq(b['low'])+' – '+freq(b['high'])
    seo_title=b['title']+' ('+span+') | RF Spectrum Atlas'
   else:
    seo_title=title+' | RF Spectrum Atlas'
   # Keep original page titles in the internal search index across staged rebuilds.
   head=head.replace('<!-- /release:head -->','<meta name="robots" content="index, follow"><meta property="og:site_name" content="RF Spectrum Atlas"><!-- /release:head -->')
   if rel=='index.html':
    head=head.replace('<!-- /release:head -->','<meta name="google-site-verification" content="uxo8fGEOjAoutHHMUZQE-I7_sTaaLUSab9UQsCxgpb0" /><!-- /release:head -->')
   if b or rel=='index.html':
    head=head.replace('<meta property="og:title" content="'+escape(title,quote=True)+'">','<meta property="og:title" content="'+escape(seo_title,quote=True)+'">')
    # Replace only the staged document title; recover it from source metadata below on repeated preparation.
    s=re.sub(r'<title>.*?</title>',lambda _: '<title>'+escape(seo_title)+'</title>',s,count=1)
  s=s.replace('</head>',head+'</head>',1);s=s.replace('</body>',f'<!-- release:body --><p id="offline-status" class="offline-note" role="status" style="text-align:center"></p><script defer src="{prefix}assets/site.js"></script><!-- /release:body --></body>',1);p.write_text(s)
  if rel!='search.html':
   row={'path':rel,'title':title,'category':DIRS.get(p.parent.name,'Reference hubs'),'summary':desc[:240],'text':norm(body)}
   if b:row.update(low=b['low'],high=b['high'])
   rows.append(row)
 (root/'assets/search-index.js').write_text('window.ATLAS_SEARCH='+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+';\n')
 if base:
  # Public HTML directory: every content page has a real crawlable link.
  # Add after extracting search text to avoid indexing the directory recursively.
  groups={}
  for row in rows:
   if row['path']=='index.html':continue
   groups.setdefault(row['category'],[]).append(row)
  sections=[]
  for group,items in sorted(groups.items()):
   links=''.join(f'<li><a href="{escape(row["path"],quote=True)}">{escape(row["title"])}</a></li>' for row in sorted(items,key=lambda row:(row.get('low',0),row['title'].casefold())))
   sections.append(f'<h3>{escape(group)} ({len(items)})</h3><ul>{links}</ul>')
  directory='<section class="panel" aria-label="Reference directory"><h2>Browse the complete reference directory</h2><p>Browse all published articles without JavaScript. This is a curated reference, not a complete national allocation register.</p><details><summary>Show all articles by category</summary>'+''.join(sections)+'</details></section>'
  index=root/'index.html';html=index.read_text()
  index.write_text(html.replace('</main>','<!-- seo:directory -->'+directory+'<!-- /seo:directory --></main>',1))
  ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns);tree=ET.Element('{'+ns+'}urlset')
  for p in pages(root):
   path=p.relative_to(root).as_posix();ET.SubElement(ET.SubElement(tree,'{'+ns+'}url'),'{'+ns+'}loc').text=base+('' if path=='index.html' else path)
  ET.ElementTree(tree).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
  (root/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')
 files=sorted([p.relative_to(root).as_posix() for p in pages(root)]+[p.relative_to(root).as_posix() for p in (root/'assets').iterdir() if p.is_file()]+['manifest.webmanifest'])
 template=(root/'sw-template.js').read_text() if (root/'sw-template.js').exists() else (ROOT/'sw-template.js').read_text()
 digest=hashlib.sha256(template.encode())
 for f in files:
  digest.update(f.encode()+b'\0');digest.update(hashlib.sha256((root/f).read_bytes()).digest())
 (root/'sw.js').write_text(template.replace('__VERSION__',digest.hexdigest()[:20]).replace('__FILES__',json.dumps(files,separators=(',',':'))))
 print(f'Indexed {len(rows)} content pages; {len(files)} offline resources; base URL: {base or "not configured"}')
def stage(dest,base):
 dest=dest.resolve()
 if dest.exists() or dest.is_relative_to(ROOT):raise ValueError('Output must be a new directory outside the source tree')
 dest.mkdir(parents=True)
 for p in ROOT.iterdir():
  if p.name in (*DIRS,'assets'):shutil.copytree(p,dest/p.name)
  elif p.suffix=='.html' or p.name in ('manifest.webmanifest','.nojekyll','sw-template.js'):shutil.copy2(p,dest/p.name)
 prepare(dest,base);(dest/'sw-template.js').unlink()
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path);ap.add_argument('--base-url');a=ap.parse_args()
 if a.output:
  u=urlsplit(a.base_url or '');assert u.scheme=='https' and u.netloc and not u.query and not u.fragment,'Supply actual HTTPS Pages base URL';stage(a.output,a.base_url.rstrip('/')+'/')
 else:prepare(ROOT)
