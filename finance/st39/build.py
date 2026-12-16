"""Generate the standalone candidate from the frozen ST29 source."""
import ast,pathlib,shlex
src=shlex.split(pathlib.Path('../st29/core.sh').read_text())[4]
s=ast.literal_eval(ast.parse(src).body[0].value)
s=s.replace('type(','T(').replace('json.loads(b)','J()').replace('json.dumps(','D(')
s=s.replace(' def C(x):',' T=type;J=lambda:json.loads(b);D=json.dumps\n def C(x):')
s=s.replace(' if a==["G"]:', ''' if a==["P"]:
  v,h=J()
  C(T(v)==T(h)==int and 0<v<=h<=10**18)
  print(max(0,100+(-85*h//v)))
 elif a==["G"]:''')
s=s.replace('    if d<=h and r>v:v,j=r,i\n    continue\n   r,d=p\n   C(-10000<=r<=10**9 and 0<=d<=10000)\n   if d<=1500 and r-d>v:v,j=r-d,i','''   else:
    r,d=p
    C(-10000<=r<=10**9 and 0<=d<=10000)
    r-=d;h=1500
   if d<=h and r>v:v,j=r,i''')
s=s.replace('10**9','1e9').replace('<=100000','<=1e5').replace('<=10000','<=1e4').replace('-10000<=','-1e4<=')
print('exec python3 -I -c '+shlex.quote('s='+repr(s)+';exec(s)')+' "$@"')
