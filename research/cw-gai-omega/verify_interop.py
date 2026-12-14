"""Regression against pinned synthetic artifacts; does not dispatch jobs."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import model

def ck(test, label):
    if not test:
        raise AssertionError(label)
    print("PASS", label)

def reject(f, label):
    try:
        f()
    except ValueError:
        ck(True, label)
    else:
        raise AssertionError(label)

g, d = (Path(p).resolve() for p in sys.argv[1:])
sys.path.insert(0, str(g))
import runner
import verify

reg = runner.read(g / "fixture.json")
whole = runner.run(reg, 48)
status = verify.verify(reg, whole)
ck(status['tasks']['blocked'] == 'blocked' and
   not any(e['task']=='blocked' for e in whole['events']), "upstream blocks child after parent exhausts retries")
ck([e['outcome'] for e in whole['events'] if e['task']=='exhaust'] == ['retry','failed'], "upstream distinguishes exhaustion from success")

key = sha256((g / 'fixture.json').read_bytes()).hexdigest()
a = [dict(id='exhaust', pin=key, task='exhaust', units=2, deps=[]),
     dict(id='blocked', pin=key, task='blocked', units=1, deps=['exhaust'])]
state, tip, trace = model.plan(a, 3)
ck(trace == [0, 0, 1], "cross-model counterexample: budget-only mapping would run blocked child")
raw = model.canonical(whole)
reject(lambda: model.plan(a,3,raw,sha256(raw).hexdigest()), "upstream log cannot be a CW checkpoint even with matching SHA")
reject(lambda: model.plan(a,3,state,tip,stop='unknown'), "unknown stop authority is refused")
t1 = verify.verify(reg, runner.run(reg,3))['tip']
reject(lambda: verify.verify(reg,whole,t1), "different valid tips cannot be substituted")

with TemporaryDirectory() as tmp:
    subprocess.run(['sh',str(d/'core.sh'),'8'],cwd=tmp,check=True,stdout=subprocess.DEVNULL,timeout=5)
    z=Path(tmp)/'dora-state.zip'
    subprocess.run([sys.executable,str(d/'verify.py'),str(z),str(d/'core.sh')],check=True,stdout=subprocess.DEVNULL,timeout=5)
    with ZipFile(z) as f: raw=f.read('state.json')
    ck(len(json.loads(raw)['nodes'])==8, "verified upstream eight-node artifact")
    reject(lambda: model.plan(a,3,raw,sha256(raw).hexdigest()), "DORA network topology is not a CW checkpoint")
