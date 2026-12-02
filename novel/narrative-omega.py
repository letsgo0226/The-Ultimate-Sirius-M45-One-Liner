"""Bounded research controller; no provider is enabled by default."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

def count(s):
    return len(re.findall(r'[\u3400-\u9fff]', '\n'.join(
        x for x in s.splitlines() if not x.startswith('#'))))

def digest(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def verify(core, old, new):
    a, b = digest(old), digest(new)
    request = dict(start='edit', blank='', input=[a],
                   rules=[['edit', a, 'done', b, 0]], limit=1)
    result = subprocess.run(['sh', str(core)], input=json.dumps(request),
                            text=True, capture_output=True, check=True, timeout=10)
    x = json.loads(result.stdout)
    if not (x['restored'] and x['halted'] and x['end']==['done',0,[[0,b]]]):
        raise ValueError('symbolic mirror verification failed')

def run(root, provider=None, approved=False):
    paths = [root/'chapters'/f'chapter-{i:03}.md' for i in range(1,51)]
    state = {p.name:p.read_text(encoding='utf-8') if p.exists() else '' for p in paths}
    def report(status):
        return dict(status=status, han=sum(map(count,state.values())),
                    gaps=[k for k,v in state.items() if count(v)<2000], reviewed=False)
    if not report('inventory')['gaps']:
        return report('review_pending')
    if not provider or not approved:
        return report('blocked_no_approved_provider')
    provider = Path(provider).resolve(strict=True)
    bible = (root/'STORY_BIBLE.md').read_text(encoding='utf-8')
    for i,p in enumerate(paths,1):
        old = state[p.name]
        if count(old)>=2000:
            continue
        feedback = []
        for attempt in range(3):
            req = dict(chapter=i, bible=bible, manuscript=state,
                       feedback=feedback, minimum_han=2000)
            try:
                result = subprocess.run([str(provider)], input=json.dumps(req,ensure_ascii=False),
                    text=True, capture_output=True, check=True, timeout=300)
                new = json.loads(result.stdout)['text']
                if not isinstance(new,str):
                    raise ValueError('invalid provider text')
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
                return report('blocked_provider_failure')
            feedback = []
            if count(new)<2000: feedback.append('insufficient length')
            if not new.startswith(old): feedback.append('preserve existing text')
            if any(new==v for k,v in state.items() if k!=p.name):
                feedback.append('duplicate chapter')
            if feedback:
                time.sleep(1)
                continue
            verify(root/'mirror-core.sh',old,new)
            p.parent.mkdir(exist_ok=True)
            if (p.read_text(encoding='utf-8') if p.exists() else '')!=old:
                return report('blocked_concurrent_edit')
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=p.parent,delete=False) as f:
                f.write(new)
                tmp = Path(f.name)
            try:
                os.replace(tmp,p)
            finally:
                tmp.unlink(missing_ok=True)
            state[p.name]=new
            time.sleep(1)
            break
        else:
            return report('blocked_gap')
    return report('review_pending')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--provider')
    p.add_argument('--approved-local-provider',action='store_true',
                   help='Operator attests provider is reviewed and has no additional cost; not a sandbox')
    a=p.parse_args()
    print(json.dumps(run(a.root,a.provider,a.approved_local_provider),ensure_ascii=False))
