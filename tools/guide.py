"""Reader summaries. Compare only versions tested on the same task."""
from html import escape

def headline(tag,title,copy,links):
 return f'<div class="wrap journal heading"><div class="rubric">{tag}</div><h1>{title}</h1><p>{copy}</p><div class="endlinks">{links}</div></div>'

def chooser(entries,aria):
 links=''.join(f'<a href="#{key}" data-pick="{key}" aria-controls="{key}">{label}</a>' for key,label,_ in entries)
 return f'<div class="wrap selector"><div class="pick" role="group" aria-label="{aria}">{links}</div>'+''.join(card for _,_,card in entries)+'</div>'

from versions import REPOS, SIZES, BASE, aggregate
import json
from pathlib import Path
catalog=json.loads(Path('tools/versions.json').read_text('utf8'))

def group(key):
 return catalog[key]['groups'][key]

def label(v):
 return escape(v.replace('mix','Mix '))

def source(key,path):
 return BASE+'aag1091/'+REPOS[key]+'/blob/'+catalog[key]['sha']+'/'+path

def file_link(key,row,title):
 return f'<a href="{source(key,row["file"])}">{title}</a>'

def summary(key):
 rows=group(key)
 latest,winners,score=aggregate(rows)
 metric,total=('Bench214',214) if key=='inkling' else ('Mini Tasks v2',512)
 newest=rows[latest]
 marks=f'{newest["score"]}/{total}' if 'score' in newest else 'No matched score yet'
 links=' + '.join(file_link(key,rows[v],label(v)) for v in winners)
 return f'<div class="versionbox"><div class="rubric">{metric} · public files</div><div><span>Latest</span>{file_link(key,newest,label(latest))}<strong>{marks}</strong></div><div><span>Best score</span><span>{links}</span><strong>{score}/{total}</strong></div><small>Latest file updated {newest["date"][:10]} UTC</small></div>'

def minis():
 lines=[]
 for size in SIZES:
  rows=catalog['mini']['groups'][size]
  latest,winners,score=aggregate(rows)
  newest=rows[latest]
  links=' + '.join(file_link('mini',rows[v],label(v)) for v in winners)
  edits='No matched score'
  if 'edits' in newest:
   edits=f'<a href="{source("mini",newest["report"])}">{newest["edits"]}/240 edits</a>'
  elif 'score' in newest:
   edits=f'{newest["score"]}/512 drafts'
  lines.append(f'<tr data-size="{size}"><th scope="row">{size}</th><td>{file_link("mini",newest,label(latest))}<small>{edits}</small></td><td>{links}<small>{score}/512 drafts</small></td></tr>')
 return '<div class="sizes"><table><thead><tr><th>Size</th><th>Latest release</th><th>Best on Mini Tasks v2</th></tr></thead><tbody>'+''.join(lines)+'</tbody></table><p>Latest shows the most recently updated public model file for each size. The raw switch test counts correct edits across 240 requests. Mini Tasks v2 checks 512 complete drafts with software assistance. Compare scores only within the same test. A + marks a tie.</p></div>'

def home(items):
 rows=[]
 names={m['repo']:m for m in items}
 for key,title in [('inkling','Inkling 2 Mini'),('mini','Mini · 500K to 10M'),('qwen','Qwen3-4B')]:
  if key=='mini':
   versions={aggregate(g)[0] for g in catalog[key]['groups'].values()}
   version=label(next(iter(versions))) if len(versions)==1 else 'By size'
  else:version=label(aggregate(group(key))[0])
  m=names.get(REPOS[key])
  downloads=f'{m["downloads"]:,} downloads in 30 days' if m else 'View releases'
  rows.append(f'<a class="releaseitem" href="/models/#{key}"><strong>{title}</strong><span>{version}</span><small>{downloads}</small></a>')
 return ''.join(rows)

def models(stamp,links,skills):
 entries=[]
 for key,title,tag,body,ls in [
 ('inkling','Inkling 2 Mini','Network schema','Use the v71 reference adapter with the Inkling base to check IOS XE settings. The highest Bench214 score measures schema knowledge. On conflict detection, v71 did better than v247-control.',[('Base model','https://huggingface.co/thinkingmachines/Inkling-2-Mini'),('Compare versions','/benchmarks/#step1')]),
 ('mini','NetConfig Mini','Switch and policy drafts','Choose a size below. The latest raw builds read the request and switch state directly. For a first assisted run, use the v12 runner with a matching v12 model. Trial 116 is an earlier timing reference.',[('v12 setup',skills),('Compare results','/benchmarks/#mini-v12')]),
 ('qwen','Qwen3-4B','Command drafts','Use the v0 release to draft Cisco IOS XE commands. It matched 233 of 252 reviewed requests. The adapters shown here take a separate switch and policy test. Always review drafts offline.',[('Run v0 locally','/mcp/#local'),('Compare adapters','/benchmarks/#openenv')])]:
  panel=summary(key) if key!='mini' else '<div class="versionbox"><div class="rubric">Five model sizes</div><h3>500K to 10M</h3><p>Size counts parameters. A larger model does not always produce a better draft.</p></div>'
  actions=links([('Model card',BASE+'aag1091/'+REPOS[key])]+ls)
  entries.append((key,title,f'<article class="family" id="{key}"><div class="readout"><div><div class="rubric">{tag}</div><h2>{title}</h2><p>{body}</p>{actions}</div>{panel}</div>'+(minis() if key=='mini' else '')+'</article>'))
 return headline('Public releases · '+stamp,'Models','Latest follows the model file, even when it is experimental. Best means the highest published score on the named test. Select a version to inspect its files.','')+chooser(entries,'Select a model family')+'<div class="wrap endlinks"><a href="/benchmarks/">All benchmarks →</a><a href="/training/">How we train →</a><a href="https://github.com/aag1091-alt/netconfig-slm">Source on GitHub →</a><a href="/mcp/models.json">Model catalog (JSON) ↓</a></div>'


def benchmarks(records,inc):
 ink=group('inkling')
 qwen=group('qwen')
 def ranked(g):
  return sorted((v for v,r in g.items() if 'score' in r),key=lambda v:(g[v]['score'],g[v]['date']),reverse=True)
 ref=['v71'] if 'v71' in ink and 'score' in ink['v71'] else []
 chosen=(ref+[v for v in ranked(ink) if v not in ref])[:3]
 qs=ranked(qwen)[:3]
 details={r[0].split()[-1]:r for r in records if r[0].startswith('Inkling')}
 def table(names,rows):
  def line(title,scores):
   return '<tr><th scope="row">'+title+'</th>'+''.join('<td>'+str(x)+'</td>' for x in scores)+'</tr>'
  return '<div class="familygrid"><table><thead><tr><th scope="col">Measure</th>'+''.join(f'<th scope="col">{n}</th>' for n in names)+'</tr></thead><tbody>'+''.join(line(*r) for r in rows)+'</tbody></table></div>'
 tabs=[]
 def add(key,name,metric,total,bars,question,body,under,summary,description,src,download):
  graph=''.join(f'<div class="scoreline"><div><span>{escape(label)}</span><strong>{v}/{total} · {v/total:.1%}</strong></div><div class="track"><i style="width:{100*v/total:.4f}%"></i></div></div>' for label,v in bars)
  tabs.append((key,name,f'<section class="family" id="{key}"><div class="readout"><div><div class="rubric">{metric}</div><h2>{question}</h2><p>{body}</p><a href="{download}">View model files →</a></div><div class="board"><div class="rubric">{under}</div>{graph}</div></div><h3>{summary}</h3><p>{description}</p>{src}</section>'))

 def scorefield(v,i):
  r=details.get(v)
  if not r or int(r[2] or -1)!=ink[v]['score'] or not r[i]:return '—'
  return r[i]+('/1680' if i==7 else '%')
 ytable=table(chosen,[(name,[scorefield(v,i) for v in chosen]) for name,i in [('Translation mean · 1,665',4),('Conflict mean · 1,680',5),('Correct conflict flags',7)]])
 add('step1','Inkling 2 Mini','Network settings · Bench214',214,[(v+(' · reference' if v in ref else ''),ink[v]['score']) for v in chosen],
 'Which settings are valid?', 'Compare the reference with the strongest alternatives on 214 schema questions. The highest score here may miss conflicts in a different test.','Correct schema answers','Can it identify conflicting requirements?', 'NetConfEval gives partial credit for translation and conflict handling. The flag checks only the yes-or-no decision. A dash means no matching detail is available.',ytable+summary('inkling')+'<a href="/assets/yang-results.csv">Schema study (CSV) →</a>','/models/#inkling')
 tabs.append(('mini-v12','Mini',f'<section class="family" id="mini-v12"><h2>How do the five sizes compare?</h2><p>Look at the test as well as the size. A model can match a draft with help from a parser and still struggle to pick the right port by itself.</p>{minis()}<a href="/training/">Why the parser matters →</a> &nbsp; <a href="/models/#mini">Find the runner →</a></section>'))
 def qfield(v,k,n):return str(qwen[v][k])+'/'+str(n) if k in qwen[v] else '—'
 qtable=table(qs,[(title,[qfield(v,k,n) for v in qs]) for title,k,n in [('Both requests correct','both',256),('Unwanted edits ↓','changes_instead_of_stop',96),('Waypoint order','waypoint',64)]])
 incident=next(r for r in inc if r[0]=='NetConfig Qwen3-4B')
 other=next(r for r in inc if r[0]=='Qwen2.5-1.5B')
 add('openenv','Qwen3-4B','Switch and policy · Mini Tasks v2',512,[(v,qwen[v]['score']) for v in qs],
 'How well do the adapters draft?', 'Each score counts complete drafts on the same 512 requests. The stable v0 command review used a different test.','Correct drafts','Where the model makes mistakes','Unwanted edits should be as low as possible. Waypoint order checks the required sequence of stops on a network path. A dash means no matching breakdown.',qtable+summary('qwen')+f'<h3>Separate test · Incident response</h3><p>NetConfig Qwen3-4B got {incident[1].split()[0]} decisions right overall. Recovery was the weak point at {incident[4]} versus {other[4]} for Qwen2.5-1.5B.</p><a href="/incident-comparison/NetConfig-results.html">Incident breakdown →</a> &nbsp; <a href="{source("qwen",qwen[qs[0]]["source"])}">Leading adapter results →</a>','/models/#qwen')
 return headline('Research results','Benchmarks','Choose a family. Compare versions on the same test, or check which Mini sizes suit your task.','')+chooser(tabs,'Select a model family')+'<div class="wrap endlinks"><a href="https://github.com/aag1091-alt/netconfig-slm">Research on GitHub →</a><a href="/how-it-works/">How the tests work →</a></div>'
