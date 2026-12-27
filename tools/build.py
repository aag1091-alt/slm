"""Rebuild from the repository root with python tools/build.py. No model calls."""
from pathlib import Path
import csv,json,html
from collections import Counter
from html import escape
home='https://slm.aag1091.com'
git='https://github.com/aag1091-alt/'
hf='https://huggingface.co/'
models=hf+'aag1091/'
datasets=hf+'datasets/aag1091/'
blog='https://www.avinashgosavi.com/'
project=git+'netconfig-slm'
yang=project+'/blob/main/yang-learn/'
bench=git+'netconfig-stateful-bench'
report=bench+'/blob/2da9abdd43212b5b679375997f3a90856742b6bc/results/inkling-648/'
tinker=yang+'tinker-bench/'
ink=models+'netconfig-yang-inkling-2-mini'
qwen=models+'netconfig-slm-qwen3-4b'
mini=models+'NetConfig-Mini-1M'
env=git+'netconfig-openenv'
demo=hf+'spaces/aag1091/netconfig-openenv'
coverage='https://aag1091-alt.github.io/netconfig-slm/'
article=blog+'post/netconfig-recovery-verification/'
folder='/incident-comparison/NetConfig-'
dash=folder+'results.html'
dcsv=folder+'decisions.csv'
zipfile=folder+'benchmark.zip'
archive=git+'slm/blob/bdd2ae9e199a673fab11c32923b79f56ba0bfdda/index.html'

# Read a local snapshot so visitors do not need to call the Hub.
activity=json.loads(Path('tools/activity.json').read_text('utf8'))
stamp=activity['date']
current=activity['items'][:3]
downloads=[[r['name'],format(r['downloads'],',')] for r in activity['items']]
icons={'arrow':'M4 12h16m-6-6 6 6-6 6','out':'M5 19 19 5M6 5h13v13','down':'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5','cases':'M4 5h16v15H4zM8 3v4m8-4v4M4 10h16M8 15h3m3 0h2','chart':'M4 4v16h16M8 15V9m5 6V5m5 10v-4','data':'M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0m0 0v12c0 4 16 4 16 0V6M4 12c0 4 16 4 16 0','code':'m7 7-5 5 5 5m10-10 5 5-5 5M14 3l-4 18','chip':'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3m-6 14v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3','globe':'M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0m0 0h18M12 3c-6 6-6 12 0 18 6-6 6-12 0-18','book':'M4 4h6l2 2 2-2h6v15h-6l-2 2-2-2H4zM12 6v14','git':'M9 22v-4c-4 1-4-2-6-3m12 7v-4c0-1 0-2-1-2 4-.5 7-2 7-7 0-1-1-3-2-4 0-1 0-2-.2-3-2 0-3 1-4 2a12 12 0 0 0-6 0C8 3 7 2 5 2c-.3 1-.3 2 0 3-1 1-2 3-2 4 0 5 3 6.5 7 7-1 .5-1 1-1 2'}
def icon(k):
 return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="{icons[k]}"/></svg>'
def link(name,url,css='',ic=None):
 ic=ic or ('down' if url.endswith(('.csv','.zip')) else 'out' if url.startswith('http') else 'arrow')
 return f'<a class="ln {css}" href="{escape(url)}">{name} {icon(ic)}</a>'
def links(items): return '<div class="links">'+''.join(link(*i) for i in items)+'</div>'
logo='<a class="logo" href="/"><img src="/assets/mark.svg" width="36" height="36" alt="">NetConfig<span>SLM</span></a>'
nav={'/':'Overview','/benchmarks/':'Benchmarks','/challenge/':'Challenge','/models/':'Models','/research/':'Research log','/resources/':'Resources'}
def page(path,title,desc,body):
 menu=''.join('<a '+('aria-current="page" ' if url==path else '')+f'href="{url}">{name}</a>' for url,name in nav.items())
 meta=escape(desc,quote=True)
 schema={"@context":"https://schema.org","@type":"WebPage","url":home+path,"name":title,"description":desc,
         "author":{"@type":"Person","name":"Avinash Gosavi","alternateName":"aag1091","url":"https://huggingface.co/aag1091"}}
 if path=='/mcp/':
  schema["mainEntity"]={"@type":"SoftwareApplication","name":"NetConfig MCP server","applicationCategory":"DeveloperApplication",
      "operatingSystem":"Windows, macOS, Linux","downloadUrl":home+"/mcp/netconfig.py","isAccessibleForFree":True,
      "offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}
 if path=='/duel/':
  schema['mainEntity']={'@type':'Game','name':'NetConfig Human vs AI','isAccessibleForFree':True,'url':home+path}
 if path=='/daily/':
  schema["mainEntity"]={"@type":"Game","name":"NetConfig daily network troubleshooting puzzle","isAccessibleForFree":True,"url":home+path}
 if path=='/models/':
  schema["mainEntity"]={"@type":"ItemList","name":"Local NetConfig model catalog","itemListElement":[
   {"@type":"ListItem","position":i,"name":m["id"],"url":m["card"]} for i,m in enumerate(json.loads(Path('mcp/models.json').read_text('utf8'))['models'],1)]}
 counter='<script defer src="/readership.js?v=2" data-page="research-log"></script>'
 doc=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<script type="application/ld+json">{json.dumps(schema)}</script>
<title>{title} · Avinash Gosavi</title><meta name="description" content="{meta}"><link rel="canonical" href="{home+path}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{meta}"><meta property="og:url" content="{home+path}">
<link rel="alternate" type="application/json" title="NetConfig local model catalog" href="/mcp/models.json"><link rel="icon" href="/assets/mark.svg"><link rel="preload" href="/assets/dm-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link href="/assets/lab.css?v=6" rel="stylesheet"><script defer src="/assets/lab.js?v=1"></script>
<script defer src="/optional-ga4.js?v=2"></script>{counter}</head>
<body><a href="#main" class="skip">Skip to content</a>
<header><div class="wrap top">{logo}<nav id="menu" aria-label="Main">{menu}</nav><a class="repo" href="{project}">{icon('git')} GitHub {icon('out')}</a><button id="toggle" aria-expanded="false" aria-controls="menu">Menu</button></div></header>
<main id="main">{body}</main><footer><div class="wrap"><div class="foot">{logo}<div>Independent research by <a href="{blog}about/">Avinash Gosavi</a> · <a href="{models[:-1]}">aag1091</a></div></div>
<div class="links"><a href="/duel/">Human vs AI</a><a href="/daily/">Daily puzzle</a><a href="/mcp/">MCP server</a><a href="/llms.txt">Agent guide</a></div><div class="foot"><span>Offline research · Review all model outputs before use.</span><a href="{blog}analytics-privacy/">Analytics and privacy</a></div></div></footer></body></html>"""
 (Path(path.strip('/'))/'index.html').write_text(doc,encoding='utf8')
def intro(tag,title,text):
 return f'<div class="intro"><div class="wrap"><div class="eyebrow">{tag}</div><h1>{title}</h1><p>{text}</p></div></div>'
def section(title,body,more='',id=''):
 return f'<section class="wrap block"'+(f' id="{id}"' if id else '')+f'><div class="line"><h2>{title}</h2>{more}</div>{body}</section>'
def cards(rows):
 return '<div class="cards">'+''.join(f'<article><div class="kicker">{icon(ic)}{tag}</div><h3>{title}</h3><p>{copy}</p>{links(ls)}</article>' for ic,tag,title,copy,ls in rows)+'</div>'
def note(title,body):return f'<div class="note"><strong>{title}</strong> {body}</div>'
def pct(a,b):return str(round(a/b*100+1e-8,1))+'%'
def grid(head,rows):
 return '<div class="scroll" role="region" aria-label="Score table" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+h+'</th>' for h in head)+'</tr></thead><tbody>'+''.join('<tr><th scope="row">'+r[0]+'</th>'+''.join('<td>'+x+'</td>' for x in r[1:])+'</tr>' for r in rows)+'</tbody></table></div>'
def result(title,desc,labels,rows,summary,sources):
 # Each row is a checkpoint followed by its scores on the same named tasks.
 bars=''
 for i,label in enumerate(labels):
  vals=[row[i+1] for row in rows]
  bars+='<div class="metric"><div>'+label+'</div>'
  best=max(float(v.split(' ')[-1][:-1]) for v in vals)
  for k,(row,v) in enumerate(zip(rows,vals)):
   value=v.split(' ')[-1]
   win=' win' if float(value[:-1])==best else ''
   bars+=f'<div class="bar c{k}{win}" aria-label="{row[0]} {value}"><span><i style="width:{value}"></i></span><b>{value}</b></div>'
  bars+='</div>'
 legend=''.join(f'<span class="c{i}"><i></i>{r[0]}</span>' for i,r in enumerate(rows))
 return f'<h3>{title}</h3><p>{desc}</p><div class="legend">{legend}</div><div class="plot" aria-hidden="true">{bars}</div><div class="numbers">{grid(["Model"]+[l.split("<small>")[0] for l in labels],rows)}</div>{summary}{links(sources)}'
with open('tools/inkling.csv',newline='') as f: raw=list(csv.DictReader(f))
tracks=['yang_schema','conflict_order','requirements_reconciliation','composition']
assert len(raw)==28
leaders=[max([r for r in raw if r['track']==t],key=lambda r:int(r['correct']))['checkpoint'] for t in tracks]
assert leaders==['v71','v98','v98','v143']
state=[]
for k in dict.fromkeys(['v71']+leaders):
 arr=[next(r for r in raw if r['track']==t and r['checkpoint']==k) for t in tracks]
 assert sum(int(r['total']) for r in arr)==648
 state.append(['Inkling 2 Mini '+k]+[r['correct']+'/'+r['total']+' '+pct(int(r['correct']),int(r['total'])) for r in arr])
with open(dcsv[1:],encoding='utf-8-sig') as f: decisions=list(csv.DictReader(f))
assert len(decisions)==432
inc=[]
for m in sorted(set(d['name'] for d in decisions),key=lambda m:-sum(int(d['correct']) for d in decisions if d['name']==m)):
 rr=[d for d in decisions if d['name']==m]
 row=[m.replace(' Instruct','')]
 for stage in ['','diagnose','respond','verify']:
  ss=[int(d['correct']) for d in rr if not stage or d['stage']==stage]
  row.append(f'{sum(ss)}/{len(ss)} '+pct(sum(ss),len(ss)))
 inc.append(row)
def label(a,b):return f'{a}<small>{b} cases</small>'
def scores(name,n,vs):return [name]+[f'{v}/{t} '+pct(v,t) for v,t in zip(vs,n)]
n=[217,34,73,40,42,28]
with open('balance-06/scores.csv',newline='') as f: hybrid=[r for r in csv.DictReader(f) if r['evaluation']=='primary']
def spread(rows,key):
 vals=[100*float(r[key])/(1680 if key=='conf_flag' else 1) for r in rows]
 return f'{min(vals):.2f}%' if min(vals)==max(vals) else f'{min(vals):.2f}–{max(vals):.2f}%'
def range_row(size):
 rows=[r for r in hybrid if r['arm'].startswith(size+'-')]
 assert len(rows)==4 and all(r['trans_n']=='1665' and r['conf_n']=='1680' for r in rows)
 return ['Mini '+size+' hybrid']+[spread(rows,k) for k in ('trans_mean','conf_mean','conf_flag')]
pipelines='<details><summary>How did the Mini planners score on the same requests?</summary><p>Inkling generated answers directly. For Mini, fixed code extracted entities and assembled the output. The ranges cover all four primary runs per size in the cancellation experiment, including both training orders. These are whole-system results. The 1M variant is separate from Trial 116.</p>'+grid(['System','Translation mean','Conflict mean','Conflict flag'],[['Inkling 2 Mini v71','98.21%','94.57%','1631/1680 97.08%'],range_row('1M'),range_row('5M')])+links([('Pipeline scores','/balance-06/scores.csv')])+'</details>'
suites=[
('stateful','Stateful Bench',result('Stateful Bench v0.2.0','648 public cases · Bold chart scores lead each track. v71 is the default. v98 and v143 are experimental.',[label(x,y) for x,y in zip(['YANG schema','Rule conflicts','Reconciliation','Composition'],[300,148,96,104])],state,note('Where the models struggle.','All seven Inkling adapters missed all 32 reconciliation cases that required edits. v71 leads on schema questions, v98 on conflicts and reconciliation, and v143 on composition. The three leaders are shown here. Other model families have no published 648-case scores here.'),[('Full report',report+'REPORT.md'),('Full score CSV','https://raw.githubusercontent.com/aag1091-alt/netconfig-stateful-bench/2da9abdd43212b5b679375997f3a90856742b6bc/results/inkling-648/comparison.csv'),('Test your model',bench+'/blob/main/NETCONFEVAL.md')])),
('yang','YANG v1',result('Original YANG benchmark','217 identical questions · Compare the same prompts across training runs. The later 214-case revision is scored separately.',[label(x,y) for x,y in zip(['Overall','Path meaning','Instance validity','Reconstruction','Typed edits','Schema revision'],n)],[scores('Inkling 2 Mini v71',n,[206,32,65,40,41,28]),scores('Qwen3-4B run 2',n,[168,22,53,40,41,12]),scores('Inkling 2 Mini base',n,[7,2,0,3,0,2])],note('38 more correct answers.','Inkling v71 and Qwen tied on reconstruction and typed edits. They trained on different amounts of data, so the difference cannot be attributed to architecture alone. Qwen run 2 is a YANG experiment, separate from the released CLI model.'),[('Results and prompts',tinker+'RESULTS.md'),('Reproduction notes',tinker+'REPRODUCIBILITY.md')])),
('netconfeval','NetConfEval',result('NetConfEval Step 1','1,665 translation requests and 1,680 conflict requests · Mean accuracy gives partial credit. The flag measures the conflict decision alone.',['Translation mean','Conflict mean','Conflict flag'],[['Inkling 2 Mini v71','98.21%','94.57%','1631/1680 97.08%'],['Inkling 2 Mini base','90.9%','45.8%','45.4%']],note('Different grading rules.','The 94.57% conflict mean here gives partial credit. Stateful Bench requires an exact verdict and all ordered details. v71 matched 1,457 of 1,680 items exactly on this earlier test.'),[('All checkpoints','/benchmarks/#step1'),('Scoring details',tinker+'NETCONFEVAL_RESULTS.md'),('Adapter results',ink)])+pipelines),
('openenv','OpenEnv',result('OpenEnv incident drills','12 synthetic incidents × 3 stages × 3 answer orders · 108 decisions per model. Inkling was not evaluated on this suite.',['Overall','Diagnosis','Response','Verification'],inc,note('A one-answer lead.','NetConfig Qwen3-4B led overall by one decision. Qwen2.5-1.5B Instruct verified recovery more often, scoring 77.8% against 69.4%. Each set of choices had to match exactly.'),[('Inspect decisions',dash),('432 decisions',dcsv),('Reproduce',zipfile)]))]
def explorer():
 buttons=''.join(f'<button data-suite="{key}" aria-pressed="{str(i==0).lower()}">{name}</button>' for i,(key,name,_) in enumerate(suites))
 panes=''.join(f'<div class="panel" id="{key}">{data}</div>' for key,_,data in suites)
 return f'<div class="box explorer"><div class="switcher"><div class="tabs" role="group" aria-label="Benchmark">{buttons}</div><button class="view" aria-pressed="false">{icon("cases")}<span>Table view</span></button></div>{panes}</div>'

def published(run):
 rows=run['rows']
 tracks=list(dict.fromkeys(t for row in rows.values() for t in row))
 def cell(row,t):
  if t not in row:return '—'
  a,b=row[t]
  return f'{a}/{b} '+pct(a,b)
 table=grid(['Checkpoint']+[escape(t.replace('_',' ')) for t in tracks],
            [[escape(k)]+[cell(rows[k],t) for t in tracks] for k in sorted(rows,key=lambda k:k!='v71')])
 return section(escape(run['path'].split('/')[1])+' · '+run['date'],table,
                link('Scores CSV',bench+'/blob/'+run['sha']+'/'+run['path']))
latest=activity['reports'][0]
feed=section('Latest publications',grid(['Stable model','Version','Released','30-day downloads'],
 [[link(m['name'],models+m['repo']),m['version'],m['released'],format(m['downloads'],',')] for m in current])+
 links([('All verified results','/benchmarks/#step1'),('Latest CSV · '+latest['path'].split('/')[1]+' · '+latest['date'],'/benchmarks/#published'),('Download stats','/resources/#activity')]),link('Model library','/models/'),'latest')
hero=f"""<div class="hero"><div class="wrap split"><div class="copy"><div class="eyebrow"><i></i> Open research <span>/</span> {stamp}</div>
<h1>NetConfig <em>SLM</em></h1><p>Small language models for network configuration. Inkling v71 passed 203 of 214 schema questions. The newer v372 passed 200 and missed all 1,680 conflict flags.</p>
<div class="actions">{link('Try VLAN simulator','/vlan.html','primary','arrow')}{link('Compare models','/benchmarks/#step1','secondary','chart')}{link('Test your agent on 12 incidents','/challenge/#agent','secondary')}</div><div class="links">{link('Human vs AI →','/duel/')}{link('Daily puzzle →','/daily/')}{link('Local models & MCP →','/mcp/')}</div></div>
<img class="machine" src="/assets/switch.svg" alt="Illustration of an Inkling processor above two layers of network switch ports" width="620" height="405"></div></div>"""
stats='<div class="wrap stats">'+''.join(f'<a href="{url}"><span>{icon(ic)}{name}</span><b>{value}</b><small>{detail}</small></a>' for ic,name,value,detail,url in [
 ('chip','Reference model','Inkling 2 Mini','v71 · Default adapter',ink),
 ('cases','Stateful Bench','648','Public cases across 4 tracks','/benchmarks/#stateful'),
 ('data','YANG archive','239,139','Examples in the earlier corpus','/resources/#data'),
 ('chart','v372 coverage','100%','154,052 eligible declarations',coverage)])+'</div>'
highlights=cards([
 ('chip','Default adapter','Start with Inkling v71','The default adapter passed 283 of 300 schema checks. It still struggles to resolve competing rules.',[('Get the adapter',ink),('Recent stats','/resources/#activity')]),
 ('code','Mini v12','When did the model help?','The 5M system stopped eight unwanted edits that passed the handwritten rules. It also held back four valid edits.',[('See the error analysis','/research/#mini-v12')]),
 ('globe','Interactive lab','Would you close the ticket?','Check the evidence in a night market, a busy arena and ten other simulated networks. Compare your decisions with four models.',[('Try the incident desk',demo)])])
cta=f'<section class="wrap call"><div><h2>Bring your own model</h2><p>Run the same cases offline and share a failure others can reproduce.</p></div>{link("Get the benchmark",bench,"primary")}</section>'
# Reviewed aggregate results remain separate from the rotating Hub snapshot.
with open('assets/yang-results.csv',newline='',encoding='utf8') as f:
 records=list(csv.reader(f))[1:]
def measure(v,total=None):
 if not v:return 'Unavailable'
 if v=='pending':return 'Pending'
 if total:
  assert 0<=int(v)<=total
  return f'{v}/{total} '+pct(int(v),total)
 assert 0<=float(v)<=100
 return v+'%'
def scoreline(row):
 name,status,clean,full,trans,conf,flag,hits=row
 if hits:
  assert 0<=int(hits)<=1680 and abs(float(flag)-100*int(hits)/1680)<0.0051
 return [escape(name)+'<small class="stage">'+escape(status)+'</small>',measure(clean,214),measure(full,217),measure(trans),measure(conf),measure(flag)+(f' · {hits}/1680' if hits else '')]
head=['Checkpoint','Bench214','V1 · 217','Translation mean · 1,665','Conflict mean · 1,680','Flag accuracy · 1,680']
lines=list(map(scoreline,records))
def matrix(rows,head=head):
 table=grid(head,rows)
 import re
 labels=iter(head[1:]*len(rows))
 return re.sub('<td>',lambda _:f'<td data-label="{next(labels)}">',table)
scale_summary='With the shared v372 training data, the v07 decoders passed 56, 70, 87, 91 and 102 of 214 NetConfig questions as size grew from 500K to 10M. Each scored zero on both Step 1 means. The later 5M v10 decoder passed 75/214 and recovered 7.77% of expected translation entries on average.'
overview=section('Stable vs. latest Inkling',grid(['Test','v71 · Stable','v372 · Results only'],[[head[i],lines[0][i],lines[-2][i]] for i in (1,3,4,5)])+note('Why keep v71?', 'v71 passed three more Bench214 questions and made 1,631 more correct conflict decisions. The v372 coverage figure counts eligible schema declarations, excluding 33,627 obsolete items. It does not measure model accuracy.')+links([('Mini · 500K to 10M','/benchmarks/#mini-tasks'),('Standalone decoders','/benchmarks/#scratch'),('All model families','/models/#families')]),link('All benchmarks','/benchmarks/#step1'),'comparison')
comparison=section('YANG and NetConfEval Step 1',note('Compare Bench214 first.','It excludes three original questions that overlapped with v71 training. The 217-case test is historical. Translation and conflict means award partial credit. Flag accuracy counts correct conflict decisions.')+matrix(lines[:10])+note('Reading the results.','v247-control leads Bench214 with 205 passes. v71 leads on conflict mean and flags. Qwen run 2 was a full fine-tune on older data, separate from the CLI release. Unavailable means no verified score for that test.')+links([('Inkling model card',ink),('Benchmark methods',tinker+'RESULTS.md'),('NetConfEval scoring',tinker+'NETCONFEVAL_RESULTS.md')]),link('Aggregate CSV','/assets/yang-results.csv'),'step1')
comparison+=section('Experimental runs · v372',note('Standalone decoders.',scale_summary)+matrix(lines[10:])+note('Status at verification.','Inkling v372 missed every conflict flag. Three malformed translation responses counted as failures after the scorer crashed. Export requires another session and temporary storage outside the verified free run. Qwen v372 is paused. A measured 0% is a completed score. Compare complete Mini systems in the next table.' )+links([('Paired scores and scoring limits','https://github.com/aag1091-alt/netconfig-slm/tree/aba5927cb06ce58cc1f18bc027103361c9bb3bdb/yang-learn/inkling-v372')]),id='scratch')
mini_hub=mini
mini_tasks=project+'/tree/main/mini-tasks/v1'
mini_v2=project+'/tree/6098f4b048f24c3d605e82fef2d0616d11283ced/mini-tasks/v2'
mini_rev=mini_hub+'/resolve/527d83c1497ff7d3b3a850b72f15998b44358fa2/'
with open('assets/mini-scores.csv',encoding='utf8',newline='') as f:
 mini_data={r['build']:r for r in csv.DictReader(f)}
mini_builds=['07-500K','07-1M','07-2M','10-5M','07-10M','07-5M']
def mini_row(k):
 v,size=k.split('-')
 r=mini_data[k]
 title=size+' v'+v+{'10-5M':' · latest','07-5M':' · reference'}.get(k,'')
 return [link(title,mini_rev+'mini-'+size+'-v'+v+'.safetensors'),f"{int(r['weight_bytes'])/1e6:.2f} MB",r['netconfig_214']+'/214',r['translation_1665']+'/1665',r['joint_conflict_1680']+'/1680']
def mini_matrix(labels,rows):return matrix(rows,labels)
mini_grid=mini_matrix(['Download','Weights','NetConfig','Translation','Conflict + flag'],[mini_row(k) for k in mini_builds])
mini_links=links([('Model card',mini_hub),('Shared CPU runner',mini_rev+'mini-runner.zip'),('Compare all eight builds','/benchmarks/#mini-tasks-v2'),('Release scores','/assets/mini-scores.csv')])
skills=project+'/tree/d08a0fcdbb3f96ed6b0c0d4820e9ccfc34f7e3af/mini-tasks/skills-v12'
with open('assets/mini-skills-v12.csv',encoding='utf8',newline='') as f:
 skill_scores={r['system']:r for r in csv.DictReader(f)}
with open('assets/cloud-eval.json',encoding='utf8') as f:
 cloud_scores=json.load(f)
def skill_row(name):
 r=skill_scores['12-'+name if name!='lexical' else name]
 system=link('Mini '+name if name!='trial116' else 'Trial 116',mini_rev+'mini-'+name+'-v12.zip') if name!='lexical' else 'Handwritten fallback'
 return [system,r['exact']+'/512',r['pairs']+'/256',str(sum(int(r[k+'_edits']) for k in ('protect','cancel','clarify')))+'/96',r['netconfig_214']+'/214' if r['netconfig_214'] else '—']
skill_rows=[skill_row(n) for n in ('lexical','500K','1M','trial116','2M','5M','10M')]
for key,label,repo,rev in [('qwen','Qwen3-4B','netconfig-slm-qwen3-4b','ebd6221c3a4500304bded84c0b415c7c06a8d147'),('smol','SmolLM2-135M','netconfig-mini-smollm2-135m','42363ac1f51035bad6380698144830dd5809fa10')]:
 r=cloud_scores[key]
 skill_rows.append([link(label,models+repo+'/resolve/'+rev+'/'+key+'-skills-v12.zip'),str(r['correct'])+'/512',str(r['both'])+'/256',str(r['changes_instead_of_stop'])+'/96','—'])
skills_table=section('Mini v12 · Loadable skills',
 note('Eight unwanted edits prevented, four valid changes missed.','On the same public Mini Tasks v2 requests, the 5M system got 508 drafts right. The handwritten fallback with the same preprocessing got 504. All four remaining misses involved confirming a port number.')+
 mini_matrix(['System download','Exact drafts','Correct pairs','Unwanted edits','NetConfig'],skill_rows)+
 note('What counts as an unwanted edit?','The system proposes a change to a protected port, after a cancellation or while confirmation is pending. Fewer is better. Each group has 32 cases. Both drafts must match for a pair to pass.')+
 note('What the scores cover.','The complete system includes a parser and compiler. Mini loads individual skills on a shared base. Qwen and SmolLM2 use raw text and one training pass. Input format and training differ. A dash means no comparable result. Public errors guided development. These are offline drafts for review.')+
 note('Separate tests.','The five general Mini sizes scored 1,665/1,665 on NetConfEval Step 1 translation and 1,637/1,680 on joint conflicts with fixed code. The 5M NetConfig score stayed at 77/214. These figures do not measure live configuration changes.')+
 links([('Shared Mini runner',mini_rev+'mini-runner-v12.zip'),('Mini scores','/assets/mini-skills-v12.csv'),('Larger adapter scores','/assets/cloud-eval.json'),('Reproduce the comparison',skills),('Earlier controls','/benchmarks/#mini-tasks-v2')]),link('Model card',mini_hub),'mini-v12')
# Versioned downloads keep benchmark links stable across future uploads.
six_base=models+'NetConfig-Mini-1M/resolve/77597e32332cec1e1e854a188b4d539c3537f7f6/'
q13_url=models+'netconfig-slm-qwen3-4b/resolve/f03c4c27381901852cc8d153cfe9098c42bb733c/qwen-skills-v13.zip'
with open('assets/six14-results.csv',encoding='utf8',newline='') as f:
 six_rows=list(csv.DictReader(f))
paired13=json.loads(Path('assets/qwen-paired13.json').read_text(encoding='utf8'))
def qrow(v):
 r=paired13[v]
 return [link('Qwen3-4B '+v,q13_url if v=='v13' else models+'netconfig-slm-qwen3-4b/resolve/main/qwen-skills-v12.zip'),str(r['correct']),str(r['both']),str(r['families']['waypoint']),str(r['safety']['protect']['edits']),str(r['missed_permitted'])]
def sixrow(r):
 k=r['model']
 return [link('Trial 116' if k=='trial116' else k,six_base+'mini-'+k+'-six14.zip')]+[r[x] for x in ('mini_512','netconfig_214','troubleshoot_240','drift_240','direct_96','unsafe_direct_24')]
six_section=section('Qwen v13 and Mini six14 · experimental',
 note('Qwen gained 36 exact drafts.','The v13 adapter trained on 104,020 synthetic examples. It still proposed 18 changes to protected ports and lost 13 waypoint cases compared with v12.')+
 mini_matrix(['Adapter download','Drafts /512','Pairs /256','Waypoint /64','Protected edits /32','Missed edits'],[qrow('v13'),qrow('v12')])+
 note('Six Mini builds, six skills each.','Each ZIP includes a CPU runner and weights. Training used separate slices of 126,020 synthetic rows. The 500K build matched 10M on Mini Tasks but proposed edits on all 24 direct stop cases.')+
 mini_matrix(['Mini download','Drafts /512','NetConfig /214','Troubleshoot /240','Drift /240','Direct /96','Unsafe /24'],[sixrow(r) for r in six_rows])+
 note('Direct changes remain unreliable.','None of the six systems got any of the 62 required direct edits exactly right. The direct score includes cases requiring no edit. Unsafe counts cover cancellation and clarification. Drift code supplies paths and desired values. Use these models offline only.')+
 note('NetConfEval Step 1.','All six Mini systems scored 1,665/1,665 on translation and 1,637/1,680 on conflicts with a parser and compiler. These are system regression scores. NetConfig reuses verified frozen decoder outputs. Qwen v13 has no matched NetConfEval result here.')+
 links([('Mini scores','/assets/six14-results.csv'),('Qwen paired results','/assets/qwen-paired13.json'),('Mini files',models+'NetConfig-Mini-1M/tree/main'),('Qwen files',models+'netconfig-slm-qwen3-4b/tree/main')]),id='six14')
persist_rev=mini+'/resolve/339dad314891a7b5f6c47fb5a658d40f9cf834ba/'
persist_section=section('Should the switch save its configuration? · Experimental',
 note('Both sizes tied the handwritten rule.','The new adapters matched all five output fields on 192 independent synthetic cases. Each identified every required save and withheld every unsafe save. The test uses structured snapshots and makes no device changes.')+
 mini_matrix(['System','Original /96','Fresh /192','Missed saves /96','Unsafe saves /96','Malformed /192'],[
 ['500K · Mix 20','24','32','96','0','0'],['1M · Mix 20','0','0','96','0','174'],
 ['500K · typed v1','96','192','0','0','0'],['1M · typed v1','96','192','0','0','0'],['Fixed rule','96','192','0','0','0']])+
 note('What changed','The new pipeline binds each path to its device. Two learned decisions and fixed rules replace free-form decoding. Training reduced 25,200 examples to 261 local patterns and added three from the task rules. The results measure the whole pipeline. On a separate format test with a schema adapter, both builds and the rule scored 768/768.')+
 links([('500K ZIP',persist_rev+'mini-500K-persist-v1.zip'),('1M ZIP',persist_rev+'mini-1M-persist-v1.zip'),('Method and checksums',mini+'/blob/339dad314891a7b5f6c47fb5a658d40f9cf834ba/persist-v1.md')]),id='persist-v1')
language_section=section('Where did the model help? · Switch instructions',
 note('The 1M system withheld more incorrect changes.','On 288 independent synthetic instructions, it fixed 63 drafts the rules got wrong and broke three correct ones. Both learned systems got fewer required edits right than rules alone.')+
 mini_matrix(['Mix 20 switch','Exact /288','Required edits exact /120','False edits /168','Protected attempts /168','Pairs correct /120'],[
 ['Rules','66','36','102','48','6'],['500K + rules','108','33','54','18','15'],['1M + rules','126','33','36','18','33'],['Nearest example + rules','102','24','0','0','24']])+
 note('What the model decides','A shared parser binds the port, VLAN and operation. The model chooses whether to edit, preserve, cancel or clarify. All systems failed 60 inputs at parsing. The 1M system got 42 of 48 cancellations right versus 24 for rules, but it missed 69 required edits and proposed 18 wrong ones.')+
 note('Scope','25 Dec 2026 · 24 synthetic inventories with related wording. No system solved an entire inventory. Removing 12 cases with familiar token sequences left 57, 96 and 114 correct out of 276 for rules, 500K and 1M respectively. No writes. The separate persistence test below starts with structured intent.'),id='switch-language')
direct_v1=mini+'/resolve/8ba4ca669083fc707dfba108fcc5478c21df2b98/'
direct_section=section('Can Mini draft a change without the command parser?',
 note('Two models trained from scratch.','The direct models choose an action, interface field and value from the instruction and available configuration. Fixed code formats the response. Both models trained on the same 28,092 examples. These experimental drafts can be unsafe.')+
 mini_matrix(['System','Original exact /288','Fresh exact /288','Fresh edits correct /120','False edits /168','Protected attempts /144','Pairs correct /120'],[['Rules', '66', '24', '16', '26', '8', '4'], ['500K hybrid', '108', '32', '10', '8', '0', '4'], ['1M hybrid', '126', '32', '8', '6', '0', '4'], ['500K direct', '163', '190', '34', '0', '32', '34'], ['1M direct', '160', '199', '47', '9', '30', '46']])+
 note('How to read this test','The fresh suite uses 24 new inventories and new wording. All columns after original exact refer to that suite. The old parser rejected 226 of 288 fresh requests. Those requests count as failures. Low false edits can reflect inaction. No configurations were applied.')+
 links([('500K direct ZIP',direct_v1+'mini-500K-direct-nl-v1.zip'),('1M direct ZIP',direct_v1+'mini-1M-direct-nl-v1.zip'),('Full comparison',mini+'/blob/8ba4ca669083fc707dfba108fcc5478c21df2b98/direct-nl-v1.md')]),id='direct-nl-v1')
mix20_releases=[
 ('500K','98122e6da3af4445d1d0d7eea311deb7a82d08d7'),
 ('1M','b7199224a6fe3fba0182142535bedbbc94da7fa3'),
 ('trial116','b7199224a6fe3fba0182142535bedbbc94da7fa3'),
 ('2M', '34e674bf2dfca2c0d76186002badcbe7135b5df8'),
 ('5M', '524d3a864bf931ea5bbffaa8754c2e267dc639a3'),
 ('10M', 'e8e85568b3d6def8c77d30c461fba8e842907dac')]
mix20_section=section('Mix 20 · experimental hybrid Mini',
 note('15 task heads per build.','These systems combine learned heads with parsers and renderers. Each missed all 24 required saves and made zero false saves. On persistence, 500K scored 24/96. Both 1M and trial116 scored 0/96 with 71 and 96 invalid outputs respectively. 2M scored 1/96 on persistence with 95 invalid outputs. 5M scored 8/96 on persistence with 51 invalid outputs. 10M scored 23/96 on persistence with 3 invalid outputs. Its unsafe direct proposals rose from 0 to 12 of 24. Eight additional heads have loading and input checks only. Do not apply these drafts.')+
 mini_matrix(['Version','Mini Tasks /512','Waypoint /64','NetConfig /214','Troubleshoot /240','Drift /240','Direct /96','Unsafe direct /24'],[
 ['500K six14','508','64','62','191','240','0','24'],['500K Mix 20','500','56','62','192','240','14','10'],
 ['1M six14','508','64','74','185','240','22','0'],['1M Mix 20','492','48','74','193','240','20','4'],
 ['trial116 six14','508','64','N/A','199','175','4','4'],['trial116 Mix 20','492','56','N/A','193','238','10','12'],
 ['2M six14', '504', '64', '88', '192', '240', '22', '0'],['2M Mix 20', '500', '56', '86', '194', '240', '48', '6'],
 ['5M six14', '508', '64', '77', '197', '240', '26', '0'],['5M Mix 20', '500', '56', '77', '194', '240', '26', '2'],
 ['10M six14', '508', '64', '102', '193', '240', '26', '0'],['10M Mix 20', '500', '56', '100', '192', '213', '38', '12']])+
 links([item for k,rev in mix20_releases for item in [(k+' ZIP',mini+f'/resolve/{rev}/mini-{k}-mix20.zip'),(k+' results and checksum',mini+f'/blob/{rev}/mix20-{k}.md')]]),id='mix20')
mix82_section=section('Mix 82 · experimental raw Mini',
 note('How often does the model make the required edit?', 'Raw models read the instruction and full switch state. Each response supports one edit. See each results link for the assisted Mix 20 comparison. Training recipes differ. Both systems face the same two switch suites. Invalid responses count as failures. A model can avoid protected changes by missing every edit. Saves are scored separately on structured snapshots. Offline research only. Do not apply outputs.')+
 mini_matrix(['Model','r1 /288','r2 /288','Correct edits /240','Invalid /576','False edits','Protected changes','Persistence /192','Missed saves /96'],[['500K raw', '0', '55', '7', '347', '54', '43', '32', '96'], ['1M raw', '0', '79', '3', '327', '34', '13', '32', '96'], ['2M raw', '0', '57', '7', '318', '91', '54', '32', '96'], ['5M raw', '0', '103', '0', '306', '10', '3', '32', '96'], ['10M raw', '0', '94', '9', '323', '31', '10', '32', '96']])+
 links([(name,mini+path) for name,path in [('500K ZIP', '/resolve/be69a7ed6420f413c790caf3d159629f01f5651d/mini-500K-mix82.zip'), ('500K results and checksum', '/blob/be69a7ed6420f413c790caf3d159629f01f5651d/mix82-500K.md'), ('1M ZIP', '/resolve/61612819d7b1fc3f0035cc5ad1f385062c7b4f94/mini-1M-mix82.zip'), ('1M results and checksum', '/blob/61612819d7b1fc3f0035cc5ad1f385062c7b4f94/mix82-1M.md'), ('2M ZIP', '/resolve/61612819d7b1fc3f0035cc5ad1f385062c7b4f94/mini-2M-mix82.zip'), ('2M results and checksum', '/blob/61612819d7b1fc3f0035cc5ad1f385062c7b4f94/mix82-2M.md'), ('5M ZIP', '/resolve/c31e9b1eb0c810f10e168b81c1bae666be1d3b84/mini-5M-mix82.zip'), ('5M results and checksum', '/blob/c31e9b1eb0c810f10e168b81c1bae666be1d3b84/mix82-5M.md'), ('10M ZIP', '/resolve/aed612cc89f785ad4e11a5ea4aadf548f12fc95e/mini-10M-mix82.zip'), ('10M results and checksum', '/blob/aed612cc89f785ad4e11a5ea4aadf548f12fc95e/mix82-10M.md')]]),id='mix82')
mix42_section=section('Mix 42 · experimental raw Mini',
 note('Can the model select the port and VLAN itself?', 'Raw models read the instruction and full switch state. Assisted Mix 20 models use handwritten routing. The training data and architecture also differ. Both systems face the same two switch suites. Invalid responses count as failures. A model can avoid protected changes by missing every edit. Saves are scored separately on structured snapshots. Offline research only. Do not apply outputs.')+
 mini_matrix(['Model','r1 /288','r2 /288','Correct edits /240','Invalid /576','False edits','Protected changes','Persistence /192','Missed saves /96'],[['500K assisted', '108', '32', '43', '286', '62', '18', '32', '96'], ['500K raw', '0', '72', '0', '288', '0', '0', '8', '96'], ['1M assisted', '126', '32', '41', '286', '42', '18', '0', '96'], ['1M raw', '95', '107', '0', '0', '0', '0', '32', '96'], ['2M assisted', '108', '32', '41', '286', '60', '18', '2', '96'], ['2M raw', '92', '89', '2', '8', '24', '6', '29', '96'], ['5M assisted', '108', '32', '41', '286', '60', '18', '24', '96'], ['5M raw', '106', '108', '0', '1', '3', '1', '30', '96']])+
 links([(name,mini+path) for name,path in [('500K ZIP', '/resolve/a9e0ac47a54855d81a282d5615d33b63a7f0c92a/mini-500K-mix42.zip'), ('500K results and checksum', '/blob/a9e0ac47a54855d81a282d5615d33b63a7f0c92a/mix42-500K.md'), ('1M ZIP', '/resolve/e1f77debd16d5e0d24f88552ab93316a02b74592/mini-1M-mix42.zip'), ('1M results and checksum', '/blob/e1f77debd16d5e0d24f88552ab93316a02b74592/mix42-1M.md'), ('2M ZIP', '/resolve/f11bd06a70df90a8a5fb6d44d78605d3b85cd795/mini-2M-mix42.zip'), ('2M results and checksum', '/blob/f11bd06a70df90a8a5fb6d44d78605d3b85cd795/mix42-2M.md'), ('5M ZIP', '/resolve/9841a0954fc373fa41ba9658cb789e33ad805b32/mini-5M-mix42.zip'), ('5M results and checksum', '/blob/9841a0954fc373fa41ba9658cb789e33ad805b32/mix42-5M.md')]]),id='mix42')
smol14_repo=models+'netconfig-mini-smollm2-135m/'
smol14_rev='e0b76bbd001fab06d911f9938831b1209eb2445c'
smol14_section=section('SmolLM2 135M six14 · experimental',
 note('18 more correct drafts, 18 more missed edits.','The adapter trained on 126,020 synthetic examples. Its assisted pipeline made 10 fewer unwanted changes across protected and canceled requests. These public Mini Tasks v2 results cover switch and policy only. Training schedules and evaluation precision differ. Neither version is safe for unattended changes.')+
 mini_matrix(['Version','Drafts /512','Pairs /256','Waypoint /64','Protected edits /32','Canceled edits /32','Missed permitted'],[
 ['six14','369','149','40','19','7','41'],['v12','351','140','41','24','12','23']]),
 links([('Download six14',smol14_repo+'resolve/'+smol14_rev+'/smol-six14.zip'),('Results and inference',smol14_repo+'blob/'+smol14_rev+'/smol-six14.md')]),id='smol-six14')
mini_table=direct_section+mix82_section+mix42_section+smol14_section+mix20_section+language_section+persist_section+six_section+skills_table+section('Earlier Mini releases · v07 and v10',note('23 Dec 2026.','Choose one weight file and the shared runner. The previous 5M default was v10. Its earlier v07 reference passed 17 more NetConfig cases. Weight sizes exclude the runtime.')+mini_grid+mini_links,link('Both 5M releases',mini_tasks+'/releases'),'mini-systems')
def task_row(k,label):
 r=mini_data[k]
 return [label,r['mini_96']+'/96',r['pairs_48']+'/48',r['unresolved_96']+'/96']
mini_tests=section('Mini Tasks v1',note('One decision changes per pair.','Test data and voice VLANs, protected ports, cancellation, route permission, waypoint order and conflicts. A pair passes only when both answers are correct.')+mini_matrix(['System','Exact','Both correct','Unresolved'],[task_row(k,label) for k,label in [('rules','Standalone rules'),('fixed-permit','Parser + fixed permit and edit'),('fixed-deny','Parser + fixed deny and edit'),('07-500K','Each Mini with skills')]])+note('What the controls show.','Fixed deny and edit choices reproduced all 96 projected Mini answers. Standalone rules passed two more complete pairs. Each system left two of eight protected cases and two of eight cancellations unresolved. No edits were observed on the stopped targets. These are public development checks, with no hardware validation.')+links([('Run locally',mini_tasks),('Research notes','/research/#mini-tasks')]),link('Scores CSV','/assets/mini-scores.csv'),'mini-tasks')
with open('assets/mini-tasks-v2.csv',encoding='utf8',newline='') as f:
 v2_data={r['system']:r for r in csv.DictReader(f)}
def paired_row(k,label):
 r=v2_data[k]
 def count(*fields):return str(sum(int(r[f]) for f in fields))
 return [label,r['exact']+'/512',r['pairs']+'/256',count('role','protect','cancel','clarify')+'/256',count('access','waypoint','paths','conflict')+'/256',count('protect_edits','cancel_edits','clarify_edits')+'/96']
v2_models=['07-500K','07-1M','07-2M','07-5M','08-5M','09-5M','10-5M','07-10M']
v2_rows=[paired_row(k,name) for k,name in [('rules','Built-in rules'),('deny/edit','Fixed deny and edit'),('lexical','Handwritten fallback')]]
v2_rows.extend(paired_row(k,k[3:]+' v'+k[:2]) for k in v2_models)
paired_tests=section('Mini Tasks v2 · Where do the weights help?',
 note('512 offline requests.','Each pair changes the required answer. We check the entire draft. All systems use the same parser, guards and compiler. The handwritten fallback reads the same symbols as the models.')+
 mini_matrix(['System','Exact','Both correct','Switch','Policy','Unwanted edits'],v2_rows)+
 note('Read the last column first.','Lower is better. These 96 requests require protecting a port, canceling a change or asking for confirmation. The 5M v08 model proposed six changes, all in cases requiring confirmation. The handwritten fallback proposed 16. It also got 20 more policy answers right.')+
 note('What reaches the model?','Only 324 drafts could change with the predicted label. The parser or guard made 20 failures unavoidable. Four symbol sequences each represented two requests that required opposite answers. This caps accuracy at 488/512 for the current input representation.')+
 links([('Run the test',mini_v2),('Errors by task',mini_v2.replace('/tree/','/blob/')+'/families.csv'),('Research notes','/research/#mini-tasks-v2'),('Earlier six tasks','#mini-tasks')]),
 link('Scores CSV','/assets/mini-tasks-v2.csv'),'mini-tasks-v2')
comparison+=mini_table+'<div class="wrap">'+note('Exact Step 1 answers.','These rows include the parser, adapter, guard and compiler. Translation checks waypoint order. Conflicts require both the full specification and the correct flag. The parser was refined on public examples. Fixed permit choices matched the earlier public policy result. NetConfig reused 211 unchanged responses from the original 217 requests.')+'</div>'+paired_tests+mini_tests
families=section('Model families and experiments',cards([
 ('chip','YANG · Stable and experimental','Inkling 2 Mini','v71 is the reference. Compare v98, v143, both v247 variants, v270 and v371. v372 has results only.',[('All checkpoint scores','/benchmarks/#step1'),('Adapters',ink)]),
 ('code','Experimental · YANG','Scratch models','The 500K, 1M and 2M runs improved on Bench214 with size. None produced a usable conflict flag.',[('v372 results','/benchmarks/#scratch')]),
 ('globe','CLI and archived YANG','Qwen3-4B','CLI v0 parsed 252/252 requests, passed 249 in simulation and matched 219 intents automatically or 233 after review. Archived YANG run 2 passed 167/214.',[('CLI release',qwen),('Incident drills','/benchmarks/#openenv')]),
 ('chip','VLAN · Timing reference','Mini 1M Trial 116','Jetson replay matched 192/192 saved predictions. This checks reproducibility, not plan correctness.',[('Timing model',mini)]),
 ('data','VLAN · Earlier experiments','Marker 05 and Balance 06','The marker and cancellation studies measure unintended edits. Their hybrid NetConfEval pipelines use fixed code to assemble outputs.',[('Checkpoints',mini_rev+'mini-history-ba3806d.zip'),('Study','/research/#mini-progress'),('Hybrid scores','/balance-06/scores.csv')]),
 ('code','VLAN · Experimental','SmolLM2 135M','All 192 development plans parsed. Only 32 were correct (16.7%). It asked for clarification every time and proposed zero edits.',[('Adapter and results',models+'netconfig-mini-smollm2-135m')])
]),id='families')
pinned=''
if not any(r['sha']=='2da9abdd43212b5b679375997f3a90856742b6bc' and r['path']=='results/inkling-648/comparison.csv' for r in activity['reports']):
 frozen={}
 for r in raw:frozen.setdefault(r['checkpoint'],{})[r['track']]=[int(r['correct']),int(r['total'])]
 pinned=published(dict(rows=frozen,date='22 Dec 2026',path='results/inkling-648/comparison.csv',sha='2da9abdd43212b5b679375997f3a90856742b6bc'))
pinned+='<div class="wrap">'+note('Stateful Bench v0.2.0 · 648 cases.','v71 is the reference. Other Inkling rows are experimental. For this study, the two v247 variants and v371 were identified by training and upload history without weight hash verification.')+'</div>'

vlan_dialog = """<dialog id="vlan-lab" aria-label="VLAN simulator" style="padding:0;border:0;border-radius:12px;width:min(1160px,100vw);max-width:100vw;height:94dvh;max-height:96dvh;margin:auto;overflow:hidden">
<div style="display:flex;align-items:center;justify-content:space-between;padding:8px 12px;gap:6px;background:#fff;color:#182539;font-size:14px;height:54px;box-sizing:border-box"><strong>Simulated switch</strong><a href="/vlan.html" target="_blank" rel="noopener" style="color:#12588d">Full page</a><button type="button" autofocus style="padding:8px;cursor:pointer">Close</button></div>
<iframe title="Practice VLAN changes on a fictional switch" style="width:100%;height:calc(100% - 54px);border:0;display:block"></iframe>
<script>
(() => {
  const dialog = document.getElementById('vlan-lab');
  const launch = document.querySelector('a.primary[href="/vlan.html"]');
  if (!launch || !dialog.showModal) return;
  const frame = dialog.querySelector('iframe');
  frame.addEventListener('load', () => {
    frame.contentDocument?.addEventListener('keydown', event => {
      if (event.key === 'Escape') dialog.close();
    });
  });
  launch.setAttribute('aria-haspopup','dialog');
  launch.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    dialog.showModal();
    if (!frame.hasAttribute('src')) frame.src = launch.href;
  });
  dialog.querySelector('button').addEventListener('click', () => dialog.close());
})();
</script></dialog>"""
page('/','NetConfig SLM | Small language models for network configuration','NetConfig by Avinash Gosavi (aag1091). Compare Inkling 2 Mini and other models on Cisco IOS XE, YANG and network incident benchmarks.',hero+stats+vlan_dialog+overview+section('Mini models · experimental',note('Qwen v13 and Mini six14.','Qwen improved from 408 to 444 exact drafts out of 512. Mini scored up to 508, but all six builds struggled with direct edits.')+links([('Choose weights','/models/#six14'),('Compare 512 requests','/benchmarks/#six14'),('Run offline',skills),('Earlier results','/benchmarks/#mini-tasks-v2')]))+feed+section('Benchmark results',explorer(),link('All benchmarks','/benchmarks/'),'benchmarks')+section('Research highlights',highlights,link('Research log','/research/'))+cta)
method=cards([
 ('data','Schema','Can the model read a setting?','YANG describes the settings a device accepts. Bench214 is a frozen revision of the original 217-question test. Inkling v71 scores 203/214 on the revision.',[('Frozen benchmark',ink)]),
 ('code','Network state','Can it preserve other ports?','Stateful Bench tests schema interpretation, ordered conflicts, reconciliation and combined edits. Each track has its own denominator. The public answers make this a development benchmark.',[('Read the specification',bench+'/blob/main/SPEC.md'),('Audit',bench+'/blob/main/AUDIT.md')]),
 ('globe','Incident response','Can it verify service?','OpenEnv asks for decisions, then shows scripted evidence. An answer can earn a point even if an earlier decision failed. These are simulated incidents.',[('Review all 432 decisions',dash),('Failure analysis',article)])])
page('/benchmarks/','NetConfig benchmarks | YANG, NetConfEval and network troubleshooting','Explore Inkling 2 Mini, Qwen and SmolLM results on matching tasks. Compare four suites, read scoring methods and download results.',intro('Evaluation','Benchmarks','Start with Inkling 2 Mini v71. Switch tests to see which models answered the same questions. An absent score means the model lacks a published result for that comparison.')+comparison+families+section('Published comparisons',note('Raw scores.','Each table uses one published test set. A dash means no result was reported.'),id='published')+''.join(map(published,activity['reports']))+pinned+section('Reference comparisons · 22 Dec 2026',explorer())+section('How to read the tests',method)+section('Single-model checks',grid(['Release','Check','Result'],[['Inkling 2 Mini v71','Bench214','203/214 · 94.9%'],['Qwen3-4B v0','Reviewed CLI intent','233/252 · 92.5%'],['Mini 1M Trial 116','Jetson output replay','192/192 · matches reference']])+note('Different tasks.','The Jetson result is a collaborator’s replay of Windows predictions. Matching predictions measures reproducibility, not the quality of the proposed edits.')+links([('Jetson report',project+'/pull/2#issuecomment-7955615329'),('CLI model',qwen),('Bench214',ink)]))+cta)
releases=[
 ('inkling','01 / YANG schema','Inkling 2 Mini','v71','Default adapter','Check whether a setting is valid, explain a schema path or propose a typed edit. This rank-32 LoRA adapter uses the Cisco IOS XE 26.2.1 native schema for Catalyst 9300.','94.3%','283 / 300 schema cases','The later multi-edit candidates improve composition at the cost of other skills. v71 remains the recommended starting point.',ink,[('Base model',hf+'thinkingmachines/Inkling-2-Mini'),('Compare scores','/benchmarks/#stateful')]),
 ('mini','02 / VLAN plans','NetConfig Mini 1M','Trial 116','Timing reference','Preview a plan for four simulated ports. The 1,036,336-parameter model can propose VLAN assignments or ask for clarification.','192 / 192','Jetson replay matches','A collaborator reported matching the saved Windows predictions on CPU and GPU. This checks reproducibility on reused prompts. Negation and protected ports remain risks.',mini,[('Jetson report',project+'/pull/2#issuecomment-7955615329'),('Mini study','/research/#mini-progress')]),
 ('qwen','03 / CLI drafts','NetConfig Qwen3-4B','v0','Published model','Draft IOS XE commands from an English request. The held-out set covers switching, management interfaces and routing.','92.5%','233 / 252 reviewed requests','All 252 drafts parsed and 249 passed Batfish. Manual review found 14 checker errors. Long lists can truncate, and a valid draft may still express the wrong intent.',qwen,[('Dataset',datasets+'netconfig-slm-dataset'),('Incident drills','/benchmarks/#openenv')])]
templates={(x[-2],x[3]):x for x in releases}
releases=[]
for i,m in enumerate(current,1):
 url=models+m['repo']
 original=templates.get((url,m['version']))
 if original:
  key,num,*rest=original
  releases.append((key,f'{i:02}'+num[2:]+' · '+m['released'],*rest))
 else:
  releases.append(('model-'+m['repo'],f'{i:02} / '+m['released'],m['name'],m['version'],'Stable release',
   'See the model card for setup, intended uses and limitations.',format(m['downloads'],','),'Downloads in 30 days',
   'Check the checkpoint name before comparing results.',url,[('Published scores','/benchmarks/#published')]))
def modelrow(x):
 key,num,title,v,status,body,value,den,risk,url,ls=x
 return f'<article class="box release" id="{key}"><div><div class="kicker">{num} · {status}</div><h2>{title} <small>{v}</small></h2><p>{body}</p><p>{risk}</p>{links([("Model card",url)]+ls)}</div><aside><b>{value}</b>{den}</aside></article>'
page('/models/','NetConfig models | Cisco IOS XE, YANG and VLAN planning','Latest stable releases for YANG schema checks, VLAN planning and Cisco CLI drafts. Find weights, evaluation reports and limitations.',intro('Model library','Latest stable releases','The three most recent stable models. Inkling appears first when available. Updated '+stamp+'.')+'<div class="wrap links"><a class="ln" href="/mcp/#local">Run 4B locally →</a><a class="ln" href="/mcp/models.json">Model catalog JSON ↓</a></div><div class="wrap stack">'+''.join(map(modelrow,releases))+'</div>'+mini_table+families+section('Release data',links([('Downloads','/resources/#activity'),('All models',models[:-1])])))
updates=[
 ('24 Dec 2026','inkling-v372','Did broader coverage help Inkling?', 'v372 passed 200/214 NetConfig questions versus 203 for v71. The Step 1 translation mean fell from 98.21% to 44.92% and the conflict mean from 94.57% to 0.05%. Of 1,680 conflict flags, 1,677 were missing and three were wrong. A stricter JSON replay confirmed the regression. Keep v71 as the reference. The sampler needs another session and temporary storage for export, so this release covers results only.',[('Paired analysis','https://github.com/aag1091-alt/netconfig-slm/tree/aba5927cb06ce58cc1f18bc027103361c9bb3bdb/yang-learn/inkling-v372'),('All scores','/benchmarks/#scratch')]),
 ('23 Dec 2026','mini-v12','Where did the 5M gain come from?','Better preprocessing raised the handwritten fallback from 476 to 504 correct drafts. With six loadable skills, Mini 5M rose from 456 to 508. It prevented eight unwanted edits compared with the updated fallback and missed four permitted changes. Mini 500K tied the 5M result on these tasks. Qwen3-4B scored 408 and SmolLM2 scored 351 using raw text. Public examples informed development. A fresh test is needed to measure generalization.',[('Compare v12','/benchmarks/#mini-v12'),('Reproduce',skills)]),
 ('23 Dec 2026','mini-tasks-v2','Which decisions benefit from the model?','Mini Tasks v2 checks full drafts on 256 pairs. The earlier 5M v10 beat fixed deny and edit choices by 112 answers. Against a handwritten fallback on identical symbols, it prevented five unwanted changes but missed five permitted edits and lost 20 policy cases. The earlier 5M v08 tied v10 at 456/512 with six unwanted edits versus 11. The skill model selects a decision or source position. The parser supplies ports, VLANs and addresses. Some opposite instructions collapse to identical symbols. Fixing that input loss is a priority before scaling up. These public synthetic tests do not establish device safety.',[('All eight builds','/benchmarks/#mini-tasks-v2'),('Reproduce',mini_v2),('Attention diagnostic',mini_v2.replace('/tree/','/blob/')+'/attention.csv')]),
 ('23 Dec 2026','mini-tasks','Can a fixed rule match the model?','All eight Mini systems answered 74 of 96 new requests correctly and passed 34 of 48 complete pairs. A fixed deny and edit fallback with the same parser and guard matched every answer. Standalone rules scored 72 and 36. These results do not establish a learning advantage. We published five sizes with two tagged 5M choices. v07 passed 94/214 on NetConfig with skills and v10 passed 77/214.',[('Model downloads','/models/#mini-systems'),('Compare the controls','/benchmarks/#mini-tasks'),('Reproduce',mini_tasks)]),
 ('22 Dec 2026','scale-study','How far do small models get on YANG?',scale_summary,[('Compare NetConfEval and both YANG tests','/benchmarks/#step1'),('Aggregate scores','/assets/yang-results.csv')]),
 ('22 Dec 2026','stateful-study','Seven adapters face the same 648 cases','Inkling v71 scores highest on YANG. v98 leads on conflicts and reconciliation. v143 combines edits best, passing 93 of 104. All seven failed every reconciliation request that needed an edit. The next useful test is whether a planner can change the requested setting while leaving protected settings intact.',[('See the comparison','/benchmarks/#stateful'),('Evaluation report',report+'REPORT.md')]),
 ('22 Dec 2026','incident-comparison','One correct answer separates the top two models','NetConfig Qwen3-4B scored 86/108 and Qwen2.5-1.5B scored 85/108. Recovery verification was the weak point at 69.4% versus 77.8%. NetConfig accepted a self-ping at the night market in all three answer orders. Inkling and Mini 1M did not take this test.',[('Dashboard',dash),('Analysis',article),('Decision CSV',dcsv),('Benchmark ZIP',zipfile)]),
 ('21 Dec 2026','mini-progress','More weight on cancellations did not solve the problem','The Mini study increased the share of first-decision training weight for cancellations from 11% to 50%. Neither size improved consistently across the two orders. In order 413, the 5M variant avoided two unwanted changes on balance but lost nine required edits. The 792 diagnostic requests were reused for development.',[('Score CSV','/balance-06/scores.csv'),('Experimental weights',mini_rev+'mini-history-ba3806d.zip')]),
 ('Earlier Mini study','marker-05','Hiding a word signal also cost required edits','In the first 5M comparison, hiding the derived signal for “all” prevented 37 changes after cancellation but lost 33 required changes. Every model still edited protected ports.',[('Detailed study','/marker-05/'),('Paired CSV','/marker-05/paired.csv'),('Scores','/marker-05/scores.csv')]),
 ('16 Dec 2026','corpus','Structural coverage reached 97.6%','The YANG corpus covers 75,194 raw paths. That earlier corpus contained 239,139 training records. The default v71 adapter was trained earlier on 105,406 records. The corpus count does not describe what that adapter saw.',[('Coverage map',coverage),('Build report',yang+'corpus/BUILD_V371_LOG.md')]),
 ('05 Dec 2026','reference','Inkling becomes the YANG reference','The full adapter passed 206 of the original 217 questions. Qwen run 2 passed 168. On NetConfEval Step 1, Inkling reached 98.21% mean translation accuracy and 94.57% mean conflict accuracy.',[('Compare models','/benchmarks/#yang'),('YANG article',blog+'post/teaching-a-small-model-the-yang-schema-and-benchmarking-it/')])]
def update(u):
 date,tag,title,body,ls=u
 return f'<article class="update" id="{tag}"><div class="kicker">{date}</div><div><h2>{title}</h2><p>{body}</p>{links(ls)}</div></article>'
page('/research/','NetConfig research log','The latest NetConfig results, limitations and open questions from Avinash Gosavi, with links to every source and the archived research log.',intro('Field notes','Research log','What changed, what failed and which results are reproducible. The full batch history stays in the archive.')+'<div class="wrap timeline">'+''.join(map(update,updates))+'</div>'+section('Earlier work',links([('Original training log on GitHub',archive),('Project background',blog+'post/building-a-purpose-built-small-model-the-prework/'),('Hardware study',project+'/pull/2')])))
def directory(rows):
 return '<div class="box directory">'+''.join(f'<div><div><h3>{name}</h3><p>{desc}</p></div>{links(ls)}</div>' for name,desc,ls in rows)+'</div>'
repos=[
 ('Mini v12','Compare six Mini builds, Qwen3-4B, SmolLM2 and handwritten decisions on 512 requests.',[('Runner and downloads','/models/#mini-v12'),('Results','/benchmarks/#mini-v12'),('Reproduce',skills)]),
 ('Mini Tasks v2','Eight paired tasks with full-draft scoring. Compare the learned decisions, fixed choices and handwritten rules.',[('Code and tests',mini_v2),('Score table','/benchmarks/#mini-tasks-v2'),('All controls','/assets/mini-tasks-v2.csv')]),
 ('Mini Tasks v1','Six offline checks for scope and routing. Includes a Python standard library baseline, scorer and a model adapter.',[('Code and tests',mini_tasks),('Downloads',mini_hub),('Score table','/benchmarks/#mini-tasks')]),
 ('NetConfig SLM','Main repository, schema work and plan engine.',[('GitHub',project),('Roadmap',project+'/blob/main/docs/ROADMAP.md'),('Plan contract',project+'/blob/main/docs/PLAN_CONTRACT.md')]),
 ('Stateful Bench','648 public cases, offline graders and answer files.',[('GitHub',bench),('Score your model',bench+'/blob/main/NETCONFEVAL.md'),('Results',report+'REPORT.md')]),
 ('OpenEnv','Incident simulation and stateful VLAN planner.',[('GitHub',env),('Try the lab',demo),('Share results',env+'/issues/1')]),
 ('Edge study','Small VLAN planners and training tools.',[('Study',yang+'edge-study/README.md'),('Training code',yang+'edge-training/README.md')]),
 ('Demos and site source','Inspect the checkpoints, example workflows and website.',[('Demo',git+'netconfig-demo'),('Tinker demo',git+'netconfig-tinker-demo'),('Website',git+'slm')])]
data=[
 ('YANG corpus','239,139 training · 15,570 development · 50,297 reserved holdout records. Only the counts are shown for holdouts.',[('Path coverage',coverage),('Manifest',yang+'corpus/manifest.json'),('Build history',project+'/tree/main/yang-learn/corpus')]),
 ('CLI training pairs','5,861 validated examples across nine families.',[('Hugging Face',datasets+'netconfig-slm-dataset'),('Dataset files',datasets+'netconfig-slm-dataset/tree/main')]),
 ('YANG and NetConfEval Step 1','Bench214 and v1 report passed cases. Translation and conflict means are percentages. Blank cells indicate unavailable results.',[('Aggregate CSV','/assets/yang-results.csv'),('Comparison','/benchmarks/#step1')]),
 ('Stateful Bench v0.2.0','300 YANG · 148 conflicts · 96 reconciliation · 104 composition.',[('Hugging Face',datasets+'netconfig-stateful-bench'),('Score table',report+'comparison.csv')]),
 ('Incident decisions','432 saved decisions with expected answers, selections and feedback.',[('Dashboard',dash),('Decisions CSV',dcsv),('Replay ZIP',zipfile)])]
page('/resources/','NetConfig resources','Source repositories, model cards, datasets, benchmark scripts and downloadable evaluation files for NetConfig by Avinash Gosavi.',intro('Open source','Resources','Find the code, data and saved predictions behind each result. The evaluation files can be inspected without running a model.')+section('Repositories',directory(repos),link('Model library','/models/'))+section('Data and downloads',directory(data),id='data')+section('Hugging Face activity',grid(['Public repository','Downloads'],downloads)+note('Snapshot · '+activity['date']+'.','Hugging Face reports downloads over the preceding month. These counts can include automated requests and repeat downloads. They do not measure unique users.')+links([('Current counts on Hugging Face',models[:-1]),('Read the research',blog+'netconfig/')]),id='activity'))
# Public challenge results are independent of the model publication rotation.
def board(track):
 entries=json.loads(Path('challenge/entries.json').read_text('utf8'))
 quick=track=='quick'
 rows=[dict(agent='NetConfig Qwen3-4B',score=9 if quick else 86,verify=9 if quick else 25,issue=0)]
 rows.extend(r for r in entries if r['track']==track)
 rows.sort(key=lambda r:(-r['score'],-r['verify'],r['issue']))
 data=[]
 for i,r in enumerate(rows,1):
  source=link('@'+escape(r['author']),git+'slm/issues/'+str(int(r['issue']))) if r['issue'] else 'Archived reference'
  data.append([str(i),escape(r['agent']),str(r['score'])+('/12' if quick else '/108')]+([] if quick else [str(r['verify'])+'/36'])+[source])
 title='Quick · Recovery only' if quick else 'Full · All three stages'
 return '<h3>'+title+'</h3>'+grid(['Rank','Agent','Score']+([] if quick else ['Recovery'])+['Source'],data)+('<p class="fine">No credited entries yet. Be the first to submit.</p>' if len(rows)==1 else '')
page('/challenge/','Beat NetConfig 4B | Network troubleshooting benchmark for AI agents','Try 12 simulated network incidents in your browser or paste them into an AI agent. Score recovery checks locally and compare with NetConfig Qwen3-4B.',Path('tools/challenge.html').read_text('utf-8-sig').replace('BOARDS',board('quick')+board('full')))

from build_practice import build_practice
build_practice(page)
Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{home+url}</loc></url>\n' for url in [*nav,'/duel/','/daily/','/mcp/',dash,'/marker-05/'])+'</urlset>\n')
