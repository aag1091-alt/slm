"""Regrade public submissions. Store no free-form issue text."""
import json, re
from pathlib import Path
from refresh_stats import get

root=Path('challenge')
key=json.loads((root/'scoring.json').read_text())
tests={name:json.loads((root/file).read_text()) for name,file in [('quick','quick.json'),('full','questions.json')]}

def grade(issue):
    if issue.get('pull_request') or issue.get('locked') or issue.get('state')!='open':
        return
    body=(issue.get('body') or '').splitlines()
    if len(body)<4 or body[0]!='NetConfig challenge v1':
        return
    _,track,model,answers=body[:4]
    if track not in tests or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 ._+/-]{0,47}',model):
        return
    choices=answers.split('.')
    if len(choices)!=len(tests[track]) or not all(re.fullmatch(r'[A-D]{1,2}|X',s) for s in choices):
        return
    hits=[k for k,v in zip(tests[track],choices) if v==key[k]['correct']]
    return dict(track=track,agent=model,author=issue['user']['login'],issue=int(issue['number']),
                score=len(hits),verify=sum(k.endswith('-verify') for k in hits))

def collect():
    entries=[]
    for page in range(1,51):
        issues=get(f'https://api.github.com/repos/aag1091-alt/slm/issues?state=open&per_page=100&page={page}')
        entries.extend(r for r in map(grade,issues) if r)
        if len(issues)<100: break
    else: raise ValueError('Incomplete issue list')
    return sorted(entries,key=lambda r:(-r['score'],-r['verify'],r['issue']))

if __name__=='__main__':
    (root/'entries.json').write_text(json.dumps(collect(),indent=2)+'\n',encoding='utf8')
