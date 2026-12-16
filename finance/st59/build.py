from pathlib import Path
import hashlib,shlex,ast
raw=Path('../st49/core.sh').read_bytes()
if hashlib.sha256(raw).hexdigest()!='8b2cc86ea864188d8932a9c1fd66d54e70c6c84fe52ae3359920e721215c3659':raise ValueError
s=ast.literal_eval(ast.parse(shlex.split(raw.decode())[4]).body[0].value)
s=s.replace('import sys,shlex,json','import sys,shlex,json,hashlib').replace(' if a==["P"]:', ' if a==["H"]:print(hashlib.sha256(b).hexdigest())\n elif a==["P"]:')
for left,right,indent in [('e=J()','u=',2),('d={}','e=J()',2),('v,h=J()','C',2),('r,d=p','C',4),('h,e=e','C',3),('d=-min(p);C(-1e4<=-d<=max(p)<=1e9)','r=',4)]:
    x=left+'\n'+' '*indent+right
    assert x in s
    s=s.replace(x,left+';'+right)
print('exec python3 -I -c '+shlex.quote('s='+repr(s)+';exec(s)')+' "$@"')
