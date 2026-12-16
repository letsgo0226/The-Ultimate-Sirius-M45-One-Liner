from pathlib import Path
import hashlib,shlex,ast
raw=Path('../st59/core.sh').read_bytes()
if hashlib.sha256(raw).hexdigest()!='ba15d0b720859a3f9074579e870d9bec595c01675d77ab8cddf18b25e468e635':raise ValueError
s=ast.literal_eval(ast.parse(shlex.split(raw.decode())[4]).body[0].value)
# Fuse adjacent simple statements in the same suite. Share the output primitive.
for left,right in [('C(len(b)<=4096)','n=1'),('d={};e=J()','C(T(e)'),('C(a==["B"])','r,f,p=J()'),('r,f,p=J()','C(T(p)'),('v=m+q*c','C(0<v'),('C(0<v<1e100)','h=max')]:
    import re
    s,n=re.subn(re.escape(left)+r'\n +'+re.escape(right),left+';'+right,s)
    if n!=1:raise ValueError(left)
s=s.replace('print(','O(').replace('_,*a=sys.argv','O=print;_,*a=sys.argv')
print('exec python3 -I -c '+shlex.quote('s='+repr(s)+';exec(s)')+' "$@"')
