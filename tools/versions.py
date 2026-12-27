"""Collect public weight-file metadata and like-for-like scores. Never fetch weights."""
import csv, io, json, re
from pathlib import Path
from urllib.parse import urljoin
from datetime import datetime
from refresh_stats import get

SIZES=('500K','1M','2M','5M','10M')
REPOS={'inkling':'netconfig-yang-inkling-2-mini','mini':'NetConfig-Mini-1M','qwen':'netconfig-slm-qwen3-4b'}
BASE='https://huggingface.co/'
def inventory(repo):
    api=BASE+'api/models/aag1091/'+repo
    info=get(api)
    sha=info['sha']
    if not re.fullmatch('[a-f0-9]{40}',sha):
        raise ValueError('Invalid repository revision')
    files={}
    url=api+'/tree/'+sha+'?recursive=true&expand=true&limit=100'
    seen=set()
    while url:
        if url in seen or not url.startswith(api+'/tree/'+sha+'?'):
            raise ValueError('Bad public inventory page')
        seen.add(url)
        rows,following=get(url,page=True)
        for row in rows:
            if row['type']=='file':
                files[row['path']]=row['lastCommit']['date']
        url=urljoin(url,following) if following else None
    if set(files)!={row['rfilename'] for row in info['siblings']}:
        raise ValueError('Incomplete public inventory')
    def read(path):
        if not path.endswith(('.csv','.md','.json')) or path not in files:
            raise ValueError('Expected public score metadata')
        return get(BASE+'aag1091/'+repo+'/raw/'+sha+'/'+path,True)
    return sha,files,read

def count(value,total):
    if type(value)==str and value.isdigit():value=int(value)
    if type(value)!=int or not 0<=value<=total:
        raise ValueError('Invalid score')
    return value

def collect(family,files,read):
    output={}
    for path,date in files.items():
        if family=='mini':
            m=re.fullmatch(r'mini-(500K|1M|2M|5M|10M)-([a-z0-9-]+)\.(?:zip|safetensors)',path)
            if not m:continue
            key,version=m.groups()
        elif family=='qwen':
            m=re.fullmatch(r'qwen-skills-(v[0-9]+)\.zip',path)
            if not m:continue
            key,version='qwen',m[1]
        else:
            m=re.fullmatch(r'checkpoints/(v[0-9]+(?:-[a-z]+)?)/adapter_model\.safetensors',path)
            if not m and path!='adapter_model.safetensors':continue
            key,version='inkling',m[1] if m else 'v71'
        row={'date':date,'file':path}
        datetime.fromisoformat(date.replace('Z','+00:00'))
        group=output.setdefault(key,{})
        if version in group:raise ValueError('Ambiguous release')
        group[version]=row
    def score(key,version,value,source):
        row=output[key].get(version)
        if row is None:return
        value=count(value,214 if family=='inkling' else 512)
        if row.get('score',value)!=value:raise ValueError('Conflicting scores')
        row.update(score=value,source=source)
    if family=='inkling':
        block=read('README.md').split('| Checkpoint | Bench214 |')[-1].split('\n\n')[0]
        for line in block.replace('**','').splitlines():
            m=re.match(r'\|\s*(v[0-9]+(?:-[a-z]+)?)(?: \([^)]+\))?\s*\|\s*(\d+)/214\s*\|',line)
            if m:score('inkling',m[1],m[2],'README.md')
    if family=='qwen':
        for path in sorted(files):
            if not re.fullmatch(r'paired[0-9]+\.json|mini-v[0-9]+-evaluation\.json',path):continue
            data=json.loads(read(path))
            if path.startswith('mini-'):data={path.split('-')[1]:data}
            for v,r in data.items():
                if v not in output['qwen']:continue
                if r.get('requests')!=512 or r.get('pairs')!=256:continue
                if r.get('errors') or r.get('exit_code',0)!=0:continue
                score('qwen',v,r['correct'],path)
                for field,n in [('both',256),('changes_instead_of_stop',96)]:
                    if field in r:output['qwen'][v][field]=count(r[field],n)
                if 'waypoint' in r.get('families',{}):
                    output['qwen'][v]['waypoint']=count(r['families']['waypoint'],64)
    if family=='mini':
        for path in sorted(files):
            m=re.fullmatch(r'mini-skills-(v\d+)\.csv',path)
            six=re.fullmatch(r'(six\d+)-results\.csv',path)
            if m or six:
                for r in csv.DictReader(io.StringIO(read(path))):
                    if six:
                        if r['model'] in SIZES:score(r['model'],six[1],r['mini_512'],path)
                    else:
                        for size in SIZES:
                            if r['system']==m[1][1:]+'-'+size:score(size,m[1],r['exact'],path)
            mix=re.fullmatch(r'(mix\d+)-(500K|1M|2M|5M|10M)\.md',path)
            if mix and mix[1] in output[mix[2]]:
                v,size=mix.groups()
                text=read(path)
                header=[]
                edits={}
                for line in text.splitlines():
                    if not line.startswith('|'):continue
                    parts=[x.strip() for x in line.strip('|').split('|')]
                    if parts[0]=='Evaluation':header=[x.lower().replace(' ','') for x in parts]
                    if parts[0]=='Mini Tasks /512' and v in header:score(size,v,parts[header.index(v)],path)
                    if parts[0].lower().endswith('raw mix '+v[3:]) and parts[0][:2] in ('r1','r2'):
                        if 'Correct edits /120' in text and len(parts)==8:
                            edits[parts[0][:2]]=count(parts[2],120)
                if len(edits)==2:output[size][v].update(edits=sum(edits.values()),report=path)
    for key in (SIZES if family=='mini' else [family]):
        if not any('score' in row for row in output[key].values()):
            raise ValueError('No comparable published score for '+key)
    return output

def aggregate(group):
    latest=max(group,key=lambda name:(group[name]['date'],name))
    best=max(row['score'] for row in group.values() if 'score' in row)
    winners=sorted(k for k,r in group.items() if r.get('score')==best)
    return latest,winners,best

def main():
    data={}
    for family,repo in REPOS.items():
        sha,files,read=inventory(repo)
        data[family]={'sha':sha,'groups':collect(family,files,read)}
        for key,group in data[family]['groups'].items():print(key,aggregate(group))
    p=Path('tools/versions.json')
    temp=p.with_suffix('.tmp')
    temp.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n',encoding='utf8')
    temp.replace(p)
if __name__=='__main__':main()
