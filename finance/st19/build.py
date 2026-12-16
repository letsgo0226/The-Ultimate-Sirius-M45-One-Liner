import pathlib,shlex
old=pathlib.Path('../payload.py').read_text()
extra=""" elif a==["R"]:
  e=json.loads(b)
  C(type(e)==list and len(e)==5)
  v=j=0
  for i,p in enumerate(e,1):
   C(type(p)==list and len(p)==2 and all(type(x)==int for x in p))
   r,d=p
   C(-10000<=r<=10**9 and 0<=d<=10000)
   if d<=1500 and r-d>v:v,j=r-d,i
  print(json.dumps([[0,0],[2,0],[0,2],[1,1],[2,1],[1,2]][j]))
"""
s=old.replace(' elif a==["L"]:',extra+' elif a==["L"]:')
print('exec python3 -I -c '+shlex.quote('s='+repr(s)+';exec(s)')+' "$@"')
