"""Reader summaries. Compare only versions tested on the same task."""
from html import escape

def headline(tag,title,copy,links):
 return f'<div class="wrap journal heading"><div class="rubric">{tag}</div><h1>{title}</h1><p>{copy}</p><div class="endlinks">{links}</div></div>'

def chooser(entries,aria):
 links=''.join(f'<a href="#{key}" data-pick="{key}" aria-controls="{key}">{label}</a>' for key,label,_ in entries)
 return f'<div class="wrap selector"><div class="pick" role="group" aria-label="{aria}">{links}</div>'+''.join(card for _,_,card in entries)+'</div>'

def benchmarks(records,skill_scores,v2_data,qwen,inc):
 # Include the stable reference and the highest Bench214 scores. Prefer flag accuracy on ties.
 chosen=sorted((r for r in records if r[0].startswith('Inkling') and r[2] and r[7]),key=lambda r:(r[1]!='Stable reference',-int(r[2]),-int(r[7])))[:3]
 versions=[(int(k[:2]),v) for k,v in v2_data.items() if k.endswith('-5M') and k[:2].isdigit()]
 versions.append((12,skill_scores['12-5M']))
 versions=sorted(versions,key=lambda a:(-int(a[1]['exact']),-a[0]))[:3]
 skills=[(f'5M v{n:02d}',r) for n,r in versions]
 def stops(r):return sum(int(r[k+'_edits']) for k in ('protect','cancel','clarify'))
 def table(names,rows):
  def line(title,scores):
   return '<tr><th scope="row">'+title+'</th>'+''.join('<td>'+str(x)+'</td>' for x in scores)+'</tr>'
  return '<div class="familygrid"><table><thead><tr><th scope="col">Measure</th>'+''.join(f'<th scope="col">{n}</th>' for n in names)+'</tr></thead><tbody>'+''.join(line(*r) for r in rows)+'</tbody></table></div>'
 tabs=[]
 def add(key,name,metric,total,bars,question,body,under,summary,description,src,download):
  graph=''.join(f'<div class="scoreline"><div><span>{escape(label)}</span><strong>{v}/{total} · {v/total:.1%}</strong></div><div class="track"><i style="width:{100*v/total:.4f}%"></i></div></div>' for label,v in bars)
  tabs.append((key,name,f'<section class="family" id="{key}"><div class="readout"><div><div class="rubric">{metric}</div><h2>{question}</h2><p>{body}</p><a href="{download}">View the stable release →</a></div><div class="board"><div class="rubric">{under}</div>{graph}</div></div><h3>{summary}</h3><p>{description}</p>{src}</section>'))
 ytable=table([r[0].split()[-1] for r in chosen],[
 ('Translation mean · 1,665',[r[4]+'%' for r in chosen]),
 ('Conflict mean · 1,680',[r[5]+'%' for r in chosen]),
 ('Correct conflict flags',[r[7]+'/1680' for r in chosen])])
 add('step1','Inkling 2 Mini','Network settings · Bench214',214,[(r[0].split()[-1]+(' · stable' if i==0 else ''),int(r[2])) for i,r in enumerate(chosen)],
 'Which settings are valid?', 'Start with v71. It answered 203 of 214 schema questions correctly. The highest scoring version, v247-control, got two more right but made more mistakes identifying conflicts.','Correct schema answers','Why we still use v71','NetConfEval tests whether the model can translate a request and spot conflicting requirements. The two means give partial credit. A flag is a yes-or-no decision. The v71 model gets the most flags right. Higher is better on all three measures.',ytable+'<p>We show the stable release and two strongest alternatives on Bench214. We removed three questions from the older 217-case test because they overlapped with training.</p><a href="/assets/yang-results.csv">All schema scores (CSV) →</a>','/models/#inkling')
 mtable=table([n.replace('5M ','') for n,_ in skills],[
 ('Both requests correct',[r['pairs']+'/256' for _,r in skills]),
 ('Unwanted edits ↓',[str(stops(r))+'/96' for _,r in skills]),
 ('Valid edits withheld ↓',[r['missed_edits'] for _,r in skills])])
 add('mini-v12','Mini 5M','Switch and policy · Mini Tasks v2',512,[(n,int(r['exact'])) for n,r in skills],
 'Does the whole draft match?', 'Here we test the 5M system separately from the 1M timing release. Version 12 matched 508 drafts. Handwritten rules with the same parser matched 504. The model prevented eight unwanted changes but held back four valid edits.','Correct drafts','What happens when the request changes?', 'Each pair changes one decision. A pair passes only when both drafts match. Unwanted edits include changing a protected port, acting after cancellation or acting before confirmation. Lower is better for both error counts.',mtable+'<p>These are the three best 5M versions on these 512 public requests, with newer versions first on ties. The parser also changed. This is a system comparison, separate from the 1M timing replay.</p><a href="/training/">See how training changed →</a> &nbsp; <a href="/assets/mini-skills-v12.csv">Skill results (CSV) →</a>','/models/#mini')
 qtable=table(['v13','v12'],[('Both requests correct',[str(qwen[v]['both'])+'/256' for v in ('v13','v12')]),('Unwanted edits ↓',[str(qwen[v]['changes_instead_of_stop'])+'/96' for v in ('v13','v12')]),('Waypoint order',[str(qwen[v]['families']['waypoint'])+'/64' for v in ('v13','v12')])])
 incident=next(r for r in inc if r[0]=='NetConfig Qwen3-4B')
 other=next(r for r in inc if r[0]=='Qwen2.5-1.5B')
 add('openenv','Qwen3-4B','Switch and policy · Mini Tasks v2',512,[(v,qwen[v]['correct']) for v in ('v13','v12')],
 'Did the newer adapter help?', 'These adapters are separate from the stable v0 release. Version 13 got 36 more right than v12, but it still proposed 18 protected changes. It also got 13 fewer routing sequences right.','Correct drafts','Where Qwen still struggles','Only two adapters have matching results here. A waypoint is a required stop along a network path. Lower is better for unwanted edits.',qtable+f'<h3>Separate test · Incident response</h3><p>NetConfig Qwen3-4B got {incident[1].split()[0]} decisions right overall. Recovery was the weak point at {incident[4]} compared with {other[4]} for Qwen2.5-1.5B. These simulated incidents are separate from both the adapters above and the v0 command review.</p><a href="/incident-comparison/NetConfig-results.html">Incident breakdown →</a> &nbsp; <a href="/assets/qwen-paired13.json">Adapter data →</a>','/models/#qwen')
 return headline('Research results','Benchmarks','Choose a model to compare up to three versions on the same task. Each family has a different test.','')+chooser(tabs,'Select a model family')+'<div class="wrap endlinks"><a href="https://github.com/aag1091-alt/netconfig-slm">Research on GitHub →</a><a href="/how-it-works/">How the tests work →</a></div>'


def models(stamp,releases,links,skills):
 entries=[]
 for key,num,title,v,status,body,value,den,risk,url,ls in releases:
  purpose,metric,unit,desc,extra={
   'inkling':('Schema checks','283 / 300','Stateful Bench · schema','Correct answers on the schema track. On the conflict track the same adapter got 17 of 148 right.',[('Compare versions','/benchmarks/#step1')]),
   'mini':('VLAN plans','192 / 192','Saved predictions matched','A repeatability check on reused inputs. This does not measure accuracy on new requests.',[('5M training and files',skills),('5M scores','/benchmarks/#mini-v12')]),
   'qwen':('CLI drafts','233 / 252','Reviewed intent matches','All 252 drafts parsed, but 19 missed the intended change after review.',[('Run locally','/mcp/#local'),('Adapter results','/benchmarks/#openenv')])
  }.get(key,('Stable release',value,den,'Download counts cannot establish model accuracy.',[]))
  card=f'<article class="box release" id="{key}"><div><div class="rubric">{purpose} · {status}</div><h2>{escape(title)} <small>{escape(v)}</small></h2><p>{body}</p><p>{risk}</p>{links([("Model card",url)]+extra+ls)}</div><aside><div class="rubric">{unit}</div><b>{metric}</b><p>{desc}</p></aside></article>'
  entries.append((key,purpose+' · '+title.replace('NetConfig ',''),card))
 return headline('Stable releases · '+stamp,'Models','Choose a release by the work you need to do. Each model produces offline drafts for review.','')+chooser(entries,'Select a stable release')+'<div class="wrap endlinks"><a href="/benchmarks/">All benchmarks →</a><a href="/training/">How we train →</a><a href="https://github.com/aag1091-alt/netconfig-slm">Source on GitHub →</a><a href="/mcp/models.json">Model catalog (JSON) ↓</a></div>'
