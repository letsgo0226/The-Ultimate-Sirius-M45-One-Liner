"""Offline policy reflection prototype. No code rewriting or provider execution."""
import json
import hashlib
import subprocess
from pathlib import Path

def encode(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':'))

def digest(x):
    return hashlib.sha256(encode(x).encode()).hexdigest()

def mirror(core, old, new):
    a,b = digest(old),digest(new)
    req = dict(start='reflect',blank='',input=[a],
               rules=[['reflect',a,'done',b,0]],limit=1)
    result = subprocess.run(['sh',str(core)],input=encode(req),text=True,
                            capture_output=True,check=True,timeout=10)
    x=json.loads(result.stdout)
    if x != dict(steps=1,halted=True,end=['done',0,[[0,b]]],restored=True):
        raise ValueError('mirror failure')

def reflect(policy, gaps):
    # Only bounded declarative policy changes; never execute generated code.
    return dict(retries=min(3,policy['retries']+int('length' in gaps)),
                continuity=policy['continuity'] or 'continuity' in gaps,
                preserve_existing=True)

def run(core, observations):
    policy=dict(retries=1,continuity=False,preserve_existing=True)
    trace=[]
    for gaps in observations[:8]:
        if not isinstance(gaps,list) or any(g not in ('length','continuity') for g in gaps):
            raise ValueError('unknown observation')
        candidate=reflect(policy,gaps)
        mirror(core,policy,candidate)
        stable=candidate==policy
        trace.append(dict(before=policy,after=candidate,gaps=gaps,
                          policy_fixed=stable))
        policy=candidate
    return dict(policy=policy,trace=trace,reviewed=False,
                manuscript_complete=False)

if __name__=='__main__':
    import sys
    print(encode(run(Path(__file__).with_name('mirror-core.sh'),json.load(sys.stdin))))
