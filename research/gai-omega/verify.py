import machine as m
import subprocess,sys,tempfile
from pathlib import Path
assert m.decode(m.encode(bytes(range(256))))==bytes(range(256))
assert m.run(m.initial(),3)==['halt',2,{'0':'1','1':'1','2':'1'}]
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'state';m.save(m.run(m.initial(),1),p)
    assert m.run(m.load(p),2)==m.run(m.initial(),3)
    p.write_text(p.read_text().replace('a','b'))
    try:m.load(p)
    except ValueError:pass
    else:raise AssertionError('tamper')
r=[(('a',),'b'),(('b',),'c')];assert m.closure({'a'},r)=={'a','b','c'}
assert m.mirror(m.mirror(r))==m.mirror(r)
p=Path(__file__).with_name('quine.py');assert subprocess.check_output([sys.executable,str(p)])==p.read_bytes()
print('PASS: encoding, transition, resume, tamper, inference, mirror, quine')
