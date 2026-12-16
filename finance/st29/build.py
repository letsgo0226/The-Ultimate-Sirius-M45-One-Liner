import shlex,ast,pathlib
src=shlex.split(pathlib.Path('../st19/core.sh').read_text())[4]
s=ast.literal_eval(ast.parse(src).body[0].value)
s=s.replace('a==["R"]','a in (["R"],["D"])').replace('  C(type(e)==list and len(e)==5)', '''  u=a==["D"]
  if u:
   C(type(e)==list)
   h,e=e
   C(type(h)==int and 0<=h<=10000)
  C(type(e)==list and len(e)==5)''').replace('len(p)==2','len(p)==(13 if u else 2)').replace('   r,d=p','''   if u:
    C(-10000<=min(p)<=max(p)<=10**9)
    d=-min(p)
    r=99*sum(p[:12])-12*d
    if d<=h and r>v:v,j=r,i
    continue
   r,d=p''')
print('exec python3 -I -c '+shlex.quote('s='+repr(s)+';exec(s)')+' "$@"')
