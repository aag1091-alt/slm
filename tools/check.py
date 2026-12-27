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
assert len(pages)==12 and '/how-it-works/' in pages and '/duel/' in pages
for path,page in pages.items():
 if path in ('/daily/','/duel/','/mcp/','/challenge/','/','/models/','/resources/','/benchmarks/','/research/'):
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
for name in ['benchmarks/index.html']:
 s=Path(name).read_text('utf8')
 for score in ['283/300 94.3%','62/148 41.9%','93/104 89.4%','206/217 94.9%','168/217 77.4%','25/36 69.4%','28/36 77.8%']:
  assert score in s,score
assert Path('models/index.html').read_text('utf8').count('class="box release"')==3
assert Path('CNAME').read_text().strip()=='slm.aag1091.com'
assert any(Path('.').glob('google*.html'))
print('Passed internal links, key scores, model count, tracking, verification and sitemap checks')

# The curated results must survive replacement of all rotating snapshots.
bench=Path('benchmarks/index.html').read_text('utf8')
for expected in ['98.21%','94.57%','1631/1680','89.31%','58.76%','50.89%',
                 '167/214','168/217','56/214','70/214','87/214','89/217',
                 'v247-control','v247-blend','v143','v98','v270','v371',
                 '0/1680','200/214','44.92%','0.05%','Results only','Unavailable','SmolLM2 135M','Trial 116',
                 'results/inkling-648/comparison.csv','/assets/yang-results.csv']:
 assert expected in bench,expected
for name in ['index.html','research/index.html','models/index.html']:
 assert '/benchmarks/#step1' in Path(name).read_text('utf8'),name
print('Passed archived, experimental and Step 1 result checks')

# Public Mini releases remain distinct from the stable selection.
for page in ['models/index.html','benchmarks/index.html']:
 text=Path(page).read_text('utf8')
 for label in ['mini-5M-v07.safetensors','mini-5M-v10.safetensors','mini-10M-v07.safetensors',
               'mini-runner.zip','/assets/mini-scores.csv','77/214','94/214','102/214']:
  assert label in text,(page,label)
assert '34/48' in bench and '36/48' in bench
print('Passed Mini release and paired controls checks')

# Full-draft results and earlier projected results must stay distinct.
import csv
with Path('assets/mini-tasks-v2.csv').open(encoding='utf8', newline='') as source:
 data={r['system']:r for r in csv.DictReader(source)}
assert len(data)==38
assert sum(k[0].isdigit() for k in data)==8
assert 'id="mini-tasks-v2"' in bench and 'id="mini-tasks"' in bench
assert '/assets/mini-tasks-v2.csv' in bench and '488/512' in bench
for k in ['rules','deny/edit','lexical']+[k for k in data if k[0].isdigit()]:
 row=data[k]
 assert row['exact']+'/512' in bench and row['pairs']+'/256' in bench
 assert int(row['exact'])==476+int(row['lex_wins'])-int(row['lex_losses'])
for path in ('index.html','research/index.html','models/index.html','resources/index.html'):
 assert '/benchmarks/#mini-tasks-v2' in Path(path).read_text('utf8'),path
print('Passed Mini Tasks v2 result checks')

for page in ('models/index.html','benchmarks/index.html'):
 text=Path(page).read_text('utf8')
 for item in ['id="mini-v12"','mini-5M-v12.zip','mini-runner-v12.zip','qwen-skills-v12.zip','smol-skills-v12.zip','508/512','504/512','408/512','351/512','0/96','8/96','20/96','36/96']:
  assert item in text,(page,item)
for page in ('models','research','benchmarks','resources','marker-05',''):
 assert ('NetConfig-Mini-'+'Experiments') not in (Path(page)/'index.html').read_text('utf8'),page
print('Passed v12 result and migration checks')
