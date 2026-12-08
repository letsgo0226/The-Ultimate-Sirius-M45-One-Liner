import json,sys
from pathlib import Path
from continuity import make,verify,digest,run
p=Path(__file__).resolve().parent
mode=sys.argv[1]
if mode=='produce':
 c=make()
 print(json.dumps(c,sort_keys=True,separators=(',',':')))
elif mode=='consume':
 c=json.loads((p/'checkpoint.json').read_text())
 tip=(p/'tip.txt').read_text().strip()
 assert verify(c,tip)==run(20)
 assert run(10,verify(c,tip))==run(30)
 for bad in (c[:-1],c[::-1],[dict(c[0],state='bad'),*c[1:]]):
  try:verify(bad,tip)
  except ValueError:pass
  else:raise AssertionError('bad chain')
 print('PASS: versioned checkpoint, fixed tip, 30-step resume, 3 counterexamples')
else:raise ValueError('mode')
