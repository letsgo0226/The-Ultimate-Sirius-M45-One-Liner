"""Rebuild the single-line sh/Python meta-Quine. Run with Python 3."""
from pathlib import Path
from shlex import quote

SOURCE = r'''import sys,shlex
a=sys.argv[1:]
def g(b):return 1+int.from_bytes(b,'little')+((1<<(8*len(b)))-1)//255
def d(n):
 if n<1:raise ValueError('positive integer required')
 x=n-1;k=(x.bit_length()+7)//8
 o=lambda k:((1<<(8*k))-1)//255
 if x<o(k):k-=1
 return (x-o(k)).to_bytes(k,'little')
def q():return 'python3 -I -c '+shlex.quote('S=%r;exec(S)'%S)+' "$@"\n'
def p(N):return 'python3 -I - "$@" <<%cPY_CODE%c\nN=%s;T=%r;exec(T)\nPY_CODE\n'%(39,39,hex(N),T)
T="""import sys
a=sys.argv[1:]
if not a or a==['run']:
 x=N-1;k=(x.bit_length()+7)//8
 o=lambda k:((1<<(8*k))-1)//255
 if x<o(k):k-=1
 sys.stdout.buffer.write((x-o(k)).to_bytes(k,'little'))
elif a==['quine']:
 print('python3 -I - "$@" <<%cPY_CODE%c\\nN=%s;T=%r;exec(T)\\nPY_CODE'%(39,39,hex(N),T))
else:sys.exit('use run or quine')"""
if not a or a==['quine']:sys.stdout.write(q())
elif a==['encode']:print(hex(g(sys.stdin.buffer.read())))
elif a==['pack']:sys.stdout.write(p(g(sys.stdin.buffer.read())))
elif 1<=len(a)<=2 and a[0] in ('decode','specialize'):
 t=a[1] if len(a)==2 else sys.stdin.read().strip()
 N=int(t,16 if t.lower().lstrip('+').startswith('0x') else 10)
 if N<1:sys.exit('positive integer required')
 if a[0]=='decode':sys.stdout.buffer.write(d(N))
 else:sys.stdout.write(p(N))
else:sys.exit('use quine, encode, decode [n], pack or specialize [n]')'''
core = ("python3 -I -c " + quote("S=%r;exec(S)" % SOURCE) + ' "$@"\n').encode("ascii")
if len(core) >= 2048 or core.count(b"\n") != 1:
    raise ValueError("one line under 2048 bytes required")
if __name__ == "__main__":
    Path(__file__).with_name("ARA-MUSIC-Omega.sh").write_bytes(core)
