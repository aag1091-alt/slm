"""Collect public NetConfig releases, rolling downloads and published score tables."""
import time, urllib.error
import csv, datetime as dt, io, json, os, re, urllib.request
from pathlib import Path
from urllib.parse import quote

INK = 'netconfig-yang-inkling-2-mini'
ORIGINAL = {INK: ('Inkling 2 Mini','v71'), 'NetConfig-Mini-1M': ('Mini 1M','Trial 116'),
            'netconfig-slm-qwen3-4b': ('Qwen3-4B','v0')}
DATA = {'netconfig-slm-dataset':'CLI dataset','netconfig-stateful-bench':'Stateful Bench dataset'}
API = 'https://api.github.com/repos/aag1091-alt/netconfig-stateful-bench/'
ISSUES = 'https://api.github.com/repos/aag1091-alt/slm/issues?'
RAW = 'https://raw.githubusercontent.com/aag1091-alt/netconfig-stateful-bench/'
HUB = 'https://huggingface.co/api/'
SAFE = r'[A-Za-z0-9][A-Za-z0-9_.-]*'

def get(url, raw=False, page=False):
    headers = {'User-Agent':'netconfig-site'}
    if url.startswith((API, ISSUES)) and os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer '+os.environ['GH_TOKEN']
    # Never forward API credentials to a redirected host.
    req = urllib.request.Request(url)
    for name, value in headers.items():
        req.add_unredirected_header(name, value)
    for delay in (15,60,180,None):
        try:
            with urllib.request.urlopen(req,timeout=30) as r:
                link_header = r.headers.get('Link','')
                data = r.read().decode('utf-8-sig')
            break
        except (urllib.error.URLError,TimeoutError) as exc:
            if delay is None or getattr(exc,'code',None) not in (None,408,429,500,502,503,504):
                raise
            print(f'Temporary error {exc}. Retrying in {delay}s',flush=True)
            time.sleep(delay)
    if page:
        following = re.search(r'<([^>]+)>;\s*rel="next"',link_header)
        return json.loads(data), following[1] if following else None
    return data if raw else json.loads(data)

def count(item):
    n = item['downloads']
    if type(n) is not int or n < 0:
        raise ValueError('Invalid download count')
    return n

def stable(items):
    found = []
    for m in items:
        owner, repo = m['id'].split('/')
        tags = set(m.get('tags',[]))
        if owner != 'aag1091' or not re.fullmatch(SAFE,repo) or not repo.lower().startswith('netconfig-'):
            continue
        if tags & {'netconfig-experimental','netconfig-retired','netconfig-prerelease'}:
            continue
        if 'netconfig-stable' in tags:
            version, = [t.removeprefix('netconfig-version-') for t in tags if t.startswith('netconfig-version-')]
            date, = [t.removeprefix('netconfig-release-') for t in tags if t.startswith('netconfig-release-')]
            if not re.fullmatch(SAFE,version):
                raise ValueError(repo)
            name = ORIGINAL.get(repo,(repo,))[0]
        elif repo in ORIGINAL:
            name,version = ORIGINAL[repo]
            date = m['createdAt'][:10]
        else:
            continue
        date = dt.date.fromisoformat(date).isoformat()
        found.append(dict(name=name,repo=repo,version=version,released=date,downloads=count(m)))
    found.sort(key=lambda m:(m['released'],m['repo']),reverse=True)
    if len({m['repo'] for m in found}) < 3:
        raise ValueError('Missing stable models')
    return sorted(found[:3],key=lambda m:m['repo']!=INK)

def scores(data):
    rows, totals = {}, {}
    for r in csv.DictReader(io.StringIO(data)):
        model, track = r['checkpoint'].strip(), r['track'].strip()
        a,b = int(r['correct']),int(r['total'])
        if not model or not track or not 0 <= a <= b or b <= 0 or totals.setdefault(track,b)!=b:
            raise ValueError('Invalid score or inconsistent denominator')
        if track in rows.setdefault(model,{}):
            raise ValueError('Duplicate score')
        rows[model][track] = [a,b]
    if not rows:
        raise ValueError('Empty comparison')
    return rows

def reports():
    tree = get(API+'git/trees/main?recursive=1')
    if tree['truncated']:
        raise ValueError('Incomplete results tree')
    candidates = []
    for entry in tree['tree']:
        path = entry['path']
        if not re.fullmatch('results/'+SAFE+'/comparison.csv',path):
            continue
        commit = get(API+'commits?sha='+tree['sha']+'&per_page=1&path='+quote(path))[0]
        candidates.append((commit['commit']['committer']['date'],path,commit['sha']))
    if not candidates:
        raise ValueError('No published results')
    return [dict(date=d[:10],path=p,sha=s,rows=scores(get(RAW+s+'/'+p,True)))
            for d,p,s in sorted(candidates,reverse=True)[:3]]

def main():
    models = stable(get(HUB+'models?author=aag1091&limit=1000'))
    ds = {m['id']:m for m in get(HUB+'datasets?author=aag1091&limit=1000')}
    datasets = [dict(repo=k,name=v,downloads=count(ds['aag1091/'+k])) for k,v in DATA.items()]
    snapshot = dict(date=dt.datetime.now(dt.timezone.utc).strftime('%d %b %Y'),
                    items=models+datasets,reports=reports())
    path = Path('tools/activity.json')
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(snapshot,indent=2)+'\n',encoding='utf8')
    tmp.replace(path)

if __name__ == '__main__':
    main()
