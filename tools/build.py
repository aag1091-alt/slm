"""Rebuild from the repository root with python tools/build.py. No model calls."""
from pathlib import Path
import csv,json,html
import guide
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
nav={'/':'Home','/how-it-works/':'How it works','/benchmarks/':'Benchmarks','/models/':'Models','/training/':'Training','/challenge/':'Challenge','/research/':'Research log'}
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
<link href="/assets/lab.css?v=7" rel="stylesheet"><link href="/assets/journal.css?v=3" rel="stylesheet"><script defer src="/assets/lab.js?v=3"></script>
<script defer src="/optional-ga4.js?v=2"></script>{counter}</head>
<body><a href="#main" class="skip">Skip to content</a>
<header><div class="wrap top">{logo}<nav id="menu" aria-label="Main">{menu}</nav><a class="repo" href="{project}">{icon('git')} GitHub {icon('out')}</a><button id="toggle" aria-expanded="false" aria-controls="menu">Menu</button></div></header>
<main id="main">{body}</main><footer><div class="wrap"><div class="foot">{logo}<div>Independent research by <a href="{blog}about/">Avinash Gosavi</a> · <a href="{models[:-1]}">aag1091</a></div></div>
<div class="links"><a href="/resources/">Resources</a><a href="/duel/">Human vs AI</a><a href="/daily/">Daily puzzle</a><a href="/mcp/">MCP server</a><a href="/llms.txt">Agent guide</a></div><div class="foot"><span>Offline research · Review all model outputs before use.</span><a href="{blog}analytics-privacy/">Analytics and privacy</a></div></div></footer></body></html>"""
 dest=Path(path.strip('/'))
 dest.mkdir(exist_ok=True)
 (dest/'index.html').write_text(doc,encoding='utf8')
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
latest=activity['reports'][0]
# Reviewed aggregate results remain separate from the rotating Hub snapshot.
with open('assets/yang-results.csv',newline='',encoding='utf8') as f:
 records=list(csv.reader(f))[1:]
scale_summary='With the shared v372 training data, the v07 decoders passed 56, 70, 87, 91 and 102 of 214 NetConfig questions as size grew from 500K to 10M. Each scored zero on both Step 1 means. The later 5M v10 decoder passed 75/214 and recovered 7.77% of expected translation entries on average.'
mini_hub=mini
mini_tasks=project+'/tree/main/mini-tasks/v1'
mini_v2=project+'/tree/6098f4b048f24c3d605e82fef2d0616d11283ced/mini-tasks/v2'
mini_rev=mini_hub+'/resolve/527d83c1497ff7d3b3a850b72f15998b44358fa2/'
skills=project+'/tree/d08a0fcdbb3f96ed6b0c0d4820e9ccfc34f7e3af/mini-tasks/skills-v12'
with open('assets/mini-skills-v12.csv',encoding='utf8',newline='') as f:
 skill_scores={r['system']:r for r in csv.DictReader(f)}
paired13=json.loads(Path('assets/qwen-paired13.json').read_text(encoding='utf8'))
with open('assets/mini-tasks-v2.csv',encoding='utf8',newline='') as f:
 v2_data={r['system']:r for r in csv.DictReader(f)}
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
roles=[
 ('Research','Defines a claim and chooses a baseline that could disprove it. A simple rule can beat a larger model.'),
 ('Data','Creates fictional device states and paired requests. Tracks which examples went into training so evaluation cases can stay separate.'),
 ('Training','Trains small models and records the checkpoint and input format needed to repeat a run.'),
 ('Runtime','Connects the model to the parser and draft compiler. Checks how the proposed change affects the rest of the configuration.'),
 ('Benchmarks','Tests a fixed version against expected outcomes and returns failures for investigation. This is an internal evaluation role.'),
 ('Releases','Checks the package, documentation and results before making a version available.'),
 ('Trials','Follows the published instructions from a clean setup and reports the first step a visitor cannot reproduce. Scripted checks do not measure human adoption.')]
buttons=''.join(f'<a href="#role-{i}" data-role="{i}">{name}</a>' for i,(name,_) in enumerate(roles))
details=''.join(f'<div id="role-{i}"><b>{name}</b><p>{text}</p></div>' for i,(name,text) in enumerate(roles))
releases=''.join(f'<a class="releaseitem" href="{models}{escape(m["repo"])}"><strong>{escape(m["name"])}</strong><span>{escape(m["version"])}</span><small>{m["downloads"]:,} downloads in 30 days</small></a>' for m in current)
front=Path('tools/home.html').read_text('utf8').replace('{{date}}',stamp).replace('{{releases}}',releases)
story=Path('tools/overview.html').read_text('utf8').replace('{{roles}}',buttons).replace('{{roletext}}',details)
page('/','NetConfig SLM | Offline network configuration research','Explore small language models for network configuration with Avinash Gosavi. Try a fictional VLAN change and inspect the evidence behind each result.',front+vlan_dialog)
page('/how-it-works/','How NetConfig works | From a request to a configuration draft','Follow a switch request through parsing, model decisions and verification. See how Avinash Gosavi organizes research with AI agents and where the models fail.',story)
training=Path('tools/training.html').read_text('utf8').replace('{{src}}',skills.replace('/tree/','/blob/')).replace('{{study}}',skills)
page('/training/','How NetConfig trains small models | Synthetic data and skills','Trace the NetConfig Mini v12 workflow from generated switch requests through filtering, six learned skills and evaluation against rules.',training)
page('/benchmarks/','NetConfig benchmarks | Inkling, Mini and Qwen','Compare up to three versions per family on matching tasks and see where the models fail.',guide.benchmarks(records,skill_scores,v2_data,paired13,inc))
releases=[
 ('inkling','01 / YANG schema','Inkling 2 Mini','v71','Default adapter','Check whether a setting is valid, explain a schema path or propose a typed edit. This rank-32 LoRA adapter uses the Cisco IOS XE 26.2.1 native schema for Catalyst 9300.','94.3%','283 / 300 schema cases','Start with v71 and its required base model. It performs better on single settings than on conflicting requirements.',ink,[('Base model',hf+'thinkingmachines/Inkling-2-Mini'),('Stateful test',report+'REPORT.md')]),
 ('mini','02 / VLAN plans','NetConfig Mini 1M','Trial 116','Timing reference','Preview a plan for four simulated ports. The 1,036,336-parameter model can propose VLAN assignments or ask for clarification.','192 / 192','Jetson replay matches','Use Trial 116 to measure replay speed. Negation and protected ports remain risks. The separate 5M v12 study tests complete drafts.',mini,[('Jetson report',project+'/pull/2#issuecomment-7955615329'),('Mini study','/research/#mini-progress')]),
 ('qwen','03 / CLI drafts','NetConfig Qwen3-4B','v0','Published model','Draft IOS XE commands from an English request. The held-out set covers switching, management interfaces and routing.','92.5%','233 / 252 reviewed requests','Check long lists for missing commands. Batfish accepted 249 drafts, but a configuration can parse and still miss the intent.',qwen,[('Dataset',datasets+'netconfig-slm-dataset'),('Incident drills',dash)])]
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
   'Check the checkpoint name before comparing results.',url,[('Benchmark results','/benchmarks/')]))
page('/models/','NetConfig models | Cisco IOS XE, YANG and VLAN planning','Choose a model for schema checks, VLAN planning or command drafts. See results, requirements and limitations.',guide.models(stamp,releases,links,skills))
updates=[
 ('24 Dec 2026','inkling-v372','Did broader coverage help Inkling?', 'v372 passed 200/214 NetConfig questions versus 203 for v71. The Step 1 translation mean fell from 98.21% to 44.92% and the conflict mean from 94.57% to 0.05%. Of 1,680 conflict flags, 1,677 were missing and three were wrong. A stricter JSON replay confirmed the regression. Keep v71 as the reference. The sampler needs another session and temporary storage for export, so this release covers results only.',[('Paired analysis','https://github.com/aag1091-alt/netconfig-slm/tree/aba5927cb06ce58cc1f18bc027103361c9bb3bdb/yang-learn/inkling-v372'),('All scores','/assets/yang-results.csv')]),
 ('23 Dec 2026','mini-v12','Where did the 5M gain come from?','Better preprocessing raised the handwritten fallback from 476 to 504 correct drafts. With six loadable skills, Mini 5M rose from 456 to 508. It prevented eight unwanted edits compared with the updated fallback and missed four permitted changes. Mini 500K tied the 5M result on these tasks. Qwen3-4B scored 408 and SmolLM2 scored 351 using raw text. Public examples informed development. A fresh test is needed to measure generalization.',[('Compare v12','/benchmarks/#mini-v12'),('Reproduce',skills)]),
 ('23 Dec 2026','mini-tasks-v2','Which decisions benefit from the model?','Mini Tasks v2 checks full drafts on 256 pairs. The earlier 5M v10 beat fixed deny and edit choices by 112 answers. Against a handwritten fallback on identical symbols, it prevented five unwanted changes but missed five permitted edits and lost 20 policy cases. The earlier 5M v08 tied v10 at 456/512 with six unwanted edits versus 11. The skill model selects a decision or source position. The parser supplies ports, VLANs and addresses. Some opposite instructions collapse to identical symbols. Fixing that input loss is a priority before scaling up. These public synthetic tests do not establish device safety.',[('Eight builds (CSV)','/assets/mini-tasks-v2.csv'),('Reproduce',mini_v2),('Attention diagnostic',mini_v2.replace('/tree/','/blob/')+'/attention.csv')]),
 ('23 Dec 2026','mini-tasks','Can a fixed rule match the model?','All eight Mini systems answered 74 of 96 new requests correctly and passed 34 of 48 complete pairs. A fixed deny and edit fallback with the same parser and guard matched every answer. Standalone rules scored 72 and 36. These results do not establish a learning advantage. We published five sizes with two tagged 5M choices. v07 passed 94/214 on NetConfig with skills and v10 passed 77/214.',[('Model downloads',mini),('Scores (CSV)','/assets/mini-scores.csv'),('Reproduce',mini_tasks)]),
 ('22 Dec 2026','scale-study','How far do small models get on YANG?',scale_summary,[('Compare leading versions','/benchmarks/#step1'),('Aggregate scores','/assets/yang-results.csv')]),
 ('22 Dec 2026','stateful-study','Seven adapters face the same 648 cases','Inkling v71 scores highest on YANG. v98 leads on conflicts and reconciliation. v143 combines edits best, passing 93 of 104. All seven failed every reconciliation request that needed an edit. The next useful test is whether a planner can change the requested setting while leaving protected settings intact.',[('See the comparison',report+'comparison.csv'),('Evaluation report',report+'REPORT.md')]),
 ('22 Dec 2026','incident-comparison','One correct answer separates the top two models','NetConfig Qwen3-4B scored 86/108 and Qwen2.5-1.5B scored 85/108. Recovery verification was the weak point at 69.4% versus 77.8%. NetConfig accepted a self-ping at the night market in all three answer orders. Inkling and Mini 1M did not take this test.',[('Dashboard',dash),('Analysis',article),('Decision CSV',dcsv),('Benchmark ZIP',zipfile)]),
 ('21 Dec 2026','mini-progress','More weight on cancellations did not solve the problem','The Mini study increased the share of first-decision training weight for cancellations from 11% to 50%. Neither size improved consistently across the two orders. In order 413, the 5M variant avoided two unwanted changes on balance but lost nine required edits. The 792 diagnostic requests were reused for development.',[('Score CSV','/balance-06/scores.csv'),('Experimental weights',mini_rev+'mini-history-ba3806d.zip')]),
 ('Earlier Mini study','marker-05','Hiding a word signal also cost required edits','In the first 5M comparison, hiding the derived signal for “all” prevented 37 changes after cancellation but lost 33 required changes. Every model still edited protected ports.',[('Detailed study','/marker-05/'),('Paired CSV','/marker-05/paired.csv'),('Scores','/marker-05/scores.csv')]),
 ('16 Dec 2026','corpus','Structural coverage reached 97.6%','The YANG corpus covers 75,194 raw paths. That earlier corpus contained 239,139 training records. The default v71 adapter was trained earlier on 105,406 records. The corpus count does not describe what that adapter saw.',[('Coverage map',coverage),('Build report',yang+'corpus/BUILD_V371_LOG.md')]),
 ('05 Dec 2026','reference','Inkling becomes the YANG reference','The full adapter passed 206 of the original 217 questions. Qwen run 2 passed 168. On NetConfEval Step 1, Inkling reached 98.21% mean translation accuracy and 94.57% mean conflict accuracy.',[('Compare models','/assets/yang-results.csv'),('YANG article',blog+'post/teaching-a-small-model-the-yang-schema-and-benchmarking-it/')])]
def update(u):
 date,tag,title,body,ls=u
 return f'<article class="update" id="{tag}"><div class="kicker">{date}</div><div><h2>{title}</h2><p>{body}</p>{links(ls)}</div></article>'
page('/research/','NetConfig research log','The latest NetConfig results, limitations and open questions from Avinash Gosavi, with links to every source and the archived research log.',intro('Field notes','Research log','What changed, what failed and which results are reproducible. Full records are available on GitHub.')+'<div class="wrap timeline">'+''.join(map(update,updates))+'</div>'+section('Earlier work',links([('Original training log on GitHub',archive),('Project background',blog+'post/building-a-purpose-built-small-model-the-prework/'),('Hardware study',project+'/pull/2')])))
def directory(rows):
 return '<div class="box directory">'+''.join(f'<div><div><h3>{name}</h3><p>{desc}</p></div>{links(ls)}</div>' for name,desc,ls in rows)+'</div>'
repos=[
 ('Latest published comparison',escape(latest['date']),[('Scores on GitHub',bench+'/blob/'+latest['sha']+'/'+latest['path'])]),
 ('Mini v12','Compare six Mini builds, Qwen3-4B, SmolLM2 and handwritten decisions on 512 requests.',[('Runner and downloads',skills),('Results','/benchmarks/#mini-v12'),('Reproduce',skills)]),
 ('Mini Tasks v2','Eight paired tasks with full-draft scoring. Compare the learned decisions, fixed choices and handwritten rules.',[('Code and tests',mini_v2),('All controls','/assets/mini-tasks-v2.csv')]),
 ('Mini Tasks v1','Six offline checks for scope and routing. Includes a Python standard library baseline, scorer and a model adapter.',[('Code and tests',mini_tasks),('Downloads',mini_hub),('Score table','/assets/mini-scores.csv')]),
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
Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{home+url}</loc></url>\n' for url in [*nav,'/resources/','/duel/','/daily/','/mcp/',dash,'/marker-05/'])+'</urlset>\n')
