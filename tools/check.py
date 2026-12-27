"""Validate generated links, evidence and required site infrastructure."""
import xml.etree.ElementTree as xml
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse
host='https://slm.aag1091.com'
class Page(HTMLParser):
 def __init__(self,path):
  super().__init__()
  self.ids=set()
  self.links=[]
  self.scripts=[]
  self.feed(path.read_text('utf8'))
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:
   assert a['id'] not in self.ids,a['id']
   self.ids.add(a['id'])
  if tag=='script' and 'src' in a: self.scripts.append(a['src'])
  for key in ('href','src'):
   if key in a:self.links.append(a[key])
def file(path):return Path(path.lstrip('/')+('index.html' if path.endswith('/') else ''))
pages={}
for loc in xml.parse('sitemap.xml').findall('.//{*}loc'):
 assert loc.text.startswith(host+'/')
 path=urlparse(loc.text).path
 pages[path]=Page(file(path))
assert len(pages)==13 and "/training/" in pages and '/how-it-works/' in pages and '/duel/' in pages
for path,page in pages.items():
 if path in ('/training/','/how-it-works/','/daily/','/duel/','/mcp/','/challenge/','/','/models/','/resources/','/benchmarks/','/research/'):
  assert '/optional-ga4.js?v=2' in page.scripts and '/readership.js?v=2' in page.scripts
 for url in page.links:
  u=urlparse(urljoin(host+path,url))
  if u.hostname!='slm.aag1091.com':continue
  assert file(u.path).is_file(),(path,url)
  if u.fragment and u.path in pages and not (u.path=='/' and u.fragment in ['mini-progress','incident-comparison']):
   assert u.fragment in pages[u.path].ids,(path,url)
front=Path('index.html').read_text('utf8')
for token in ['508<small> / 512','203<small> / 214','25<small> / 36','/how-it-works/','/vlan.html','id="vlan-lab"']:
 assert token in front,token
assert front.count('class="releaseitem"')==3
assert Path('how-it-works/index.html').read_text('utf8').count('data-role=')==7
# The website compares only like-for-like results for three families.
bench=Path('benchmarks/index.html').read_text('utf8')
models=Path('models/index.html').read_text('utf8')
training=Path('training/index.html').read_text('utf8')
for html in (bench,models):
 assert html.count('data-pick=')==3
 for noise in ('/archive/',):
  assert noise not in html,noise
from versions import SIZES,aggregate
import json
versions=json.loads(Path('tools/versions.json').read_text('utf8'))
for html in (models,bench):
 assert html.count('data-size=')==5
 for family,info in versions.items():
  for key,group in info['groups'].items():
   latest,winners,value=aggregate(group)
   for v in [latest]+winners:
    assert info['sha']+'/'+group[v]['file'] in html
   assert str(value)+('/214' if family=='inkling' else '/512') in html
 for size in SIZES:assert 'data-size="'+size+'"' in html
assert all(1<=part.count('class="scoreline"')<=3 for part in bench.split('class="family"')[1::2])
for score in ['25/36 69.4%','28/36 77.8%']:assert score in bench,score
for token in ('81,000','6,755','4,766','48,128','508 / 512','504 / 512','specialize.py','pruning.json'):
 assert token in training,token
assert training.count('data-pick=')==3 and training.count('<dt>')==6
assert Path('CNAME').read_text().strip()=='slm.aag1091.com'
assert any(Path('.').glob('google*.html'))
print('Passed links, family limits, training, tracking, verification and sitemap checks')
# Keep source records verifiable even when their tables are no longer on the site.
import csv
with Path('assets/mini-tasks-v2.csv').open(encoding='utf8', newline='') as source:
 data={r['system']:r for r in csv.DictReader(source)}
assert len(data)==38
assert sum(k[0].isdigit() for k in data)==8
for k in ['rules','deny/edit','lexical']+[k for k in data if k[0].isdigit()]:
 row=data[k]
 assert int(row['exact'])==476+int(row['lex_wins'])-int(row['lex_losses'])
with Path('assets/yang-results.csv').open(encoding='utf8') as f:
 for row in csv.DictReader(f):
  if row['flag_correct']:
   assert abs(int(row['flag_correct'])/1680*100-float(row['flag_pct']))<.0051
print('Validated historical CSV records')
