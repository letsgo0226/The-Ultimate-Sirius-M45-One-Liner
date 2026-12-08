from core import *
import sys
from pathlib import Path
s={'q':'a','h':0,'t':{},'rules':{'a':{'_':['a','1',1]}}}
if sys.argv[1]=='produce':
 Path('checkpoint.json').write_text(pack(run(s,17)))
else:
 p=Path('checkpoint.json').read_text(); assert unpack(p)==run(s,17)
 assert run(unpack(p),23)==run(s,40)
 for a in range(41):assert run(unpack(pack(run(s,a))),40-a)==run(s,40)
 try:unpack(p.replace('0x','0x1',1))
 except ValueError:pass
 else:raise AssertionError('tamper')
 print('PASS: 41 splits, checkpoint integrity, resume')
