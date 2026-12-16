"""Finite description-length search over six semantic rewrites."""
from pathlib import Path
import shlex,ast,hashlib
src=Path('../st39/core.sh').read_bytes()
if hashlib.sha256(src).hexdigest()!='17c497fb9ee6c2f6d7aef8d0c56cb695d239bb34f52b4fd465287d2ef03c500a':raise ValueError
s=ast.literal_eval(ast.parse(shlex.split(src.decode())[4]).body[0].value)
def emit(body):
    compile(body,'core','exec')
    return ('exec python3 -I -c '+shlex.quote('s='+repr(body)+';exec(s)')+' "$@"\n').encode('ascii')
assert emit(s)==src
rules=[
 [('T=type;','T=type;I=int;'),('==int','==I'),('(int,float)','(I,float)')],
 [('T=type;','T=type;L=list;'),('==list','==L')],
 [('n=1\n  for x in b:n=n*257+x+1\n  r=[]','n=1;r=[]\n  for x in b:n=n*257+x+1')],
 [('C(-1e4<=min(p)<=max(p)<=1e9)\n    d=-min(p)','d=-min(p);C(-1e4<=-d<=max(p)<=1e9)')],
 [('a=sys.argv[1:]','_,*a=sys.argv'),('100+(-85*h//v)','100+-85*h//v')],
 [('m=h=1000\n  q=l=n=0\n  g=1-f/10000','m=h=1000;q=l=n=0;g=1-f/1e4'),('o,c=r[i]\n   y=r[i-1][1]','o,c=r[i];y=r[i-1][1]')]]
def generate(mask):
    b=s
    for i,rule in enumerate(rules):
        if mask>>i&1:
            for x,y in rule:
                assert x in b
                b=b.replace(x,y)
    return b
if __name__=='__main__':
    sizes=['mask,payload_bytes,wrapper_bytes,total_bytes']
    variants=[]
    for m in range(64):
        body=generate(m)
        candidate=emit(body)
        sizes.append(f'{m},{len(body)},{len(candidate)-len(body)},{len(candidate)}')
        variants.append((len(candidate),m,candidate))
    Path('lengths.csv').write_text('\n'.join(sizes)+'\n')
    n,m,b=min(variants)
    Path('core.sh').write_bytes(b)
    print('best',n,'mask',m)
