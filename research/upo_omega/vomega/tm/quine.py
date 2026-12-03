"""Build the bounded sub-2-KiB data-only shell Quine."""
from pathlib import Path
from shlex import quote

S=r'''import sys,json
a=sys.argv[1:];b=sys.stdin.buffer
def o(k):return ((1<<(8*k))-1)//255
def data():
 x=b.read(300001)
 if len(x)>300000:sys.exit("size")
 return x
if a in ([],["quine"]):
 import shlex
 print("python3 -I -c "+shlex.quote("S=%r;exec(S)"%S)+" "+chr(34)+"$@"+chr(34))
elif a==["encode"]:
 x=data()
 if len(x)>149990:sys.exit("encode cap")
 print(hex(1+o(len(x))+int.from_bytes(x,"little")))
elif a==["decode"]:
 x=int(data().strip(),16)-1
 if x<0:sys.exit("code")
 k=(x.bit_length()+7)//8
 if x<o(k):k-=1
 sys.stdout.buffer.write((x-o(k)).to_bytes(k,"little"))
elif a==["run"]:
 z=json.loads(data());m=z["machine"];p=z["tape"];l=z["limit"]
 if type(l)!=int or not 0<=l<=4096 or len(p)>128:sys.exit("limit")
 if any(type(x)!=int or not 0<=x<=257 for x in p):sys.exit("tape")
 if any(type(x)!=int or type(y)!=int or not 0<=x<=257 or not 0<=y<=257 or type(d)!=int or d not in (-1,0,1) for q,x,r,y,d in m["rules"]):sys.exit("rule")
 t={(q,a):(r,b,d) for q,a,r,b,d in m["rules"]}
 if len(t)!=len(m["rules"]):sys.exit("duplicate")
 q=m["q0"];h=0;w=dict(enumerate(p));k=0
 while k<l and q not in m["final"] and (q,w.get(h,256)) in t:
  q,b,d=t[q,w.get(h,256)];w[h]=b;h+=d;k+=1
 print(json.dumps([q,h,k,sorted((i,b) for i,b in w.items() if b!=256)],separators=(",",":")))
else:sys.exit("use quine, encode, decode or run")'''
line=("python3 -I -c "+quote("S=%r;exec(S)"%S)+' "$@"\n').encode()
if len(line)>=2048 or line.count(b"\n")!=1:raise ValueError("capacity")
if __name__=="__main__":
    Path(__file__).resolve().parent.parent.joinpath("UPO-Omega.sh").write_bytes(line)
