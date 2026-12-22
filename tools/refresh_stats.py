"""Refresh public download counts, then run python tools/build.py. No credentials."""
import datetime,json,urllib.request
from pathlib import Path
names={'netconfig-yang-inkling-2-mini':'Inkling 2 Mini','NetConfig-Mini-1M':'Mini 1M','netconfig-slm-qwen3-4b':'Qwen3-4B','netconfig-slm-dataset':'CLI dataset','netconfig-stateful-bench':'Stateful Bench dataset'}
counts={}
for kind in ('models','datasets'):
    with urllib.request.urlopen('https://huggingface.co/api/'+kind+'?author=aag1091',timeout=20) as f:
        for item in json.load(f):
            if item['id'].startswith('aag1091/'):
                counts[item['id'].split('/')[1]]=int(item['downloads'])
activity={'date':datetime.date.today().strftime('%d %b %Y'),'items':[{'name':label,'repo':slug,'downloads':counts[slug]} for slug,label in names.items()]}
Path('tools/activity.json').write_text(json.dumps(activity,indent=2)+'\n',encoding='utf8')
