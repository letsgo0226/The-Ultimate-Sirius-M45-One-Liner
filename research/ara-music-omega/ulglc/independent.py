"""Independent finite MDL receipt verification; imports no optimizer."""
import hashlib, json, math, sys

NAMES=["literal","constant","two-phase","three-phase","golden-Q64","sqrt-prime-Q64","spiral-Q64","grammar-parity"]

def primes(n):
    out=[]
    for p in range(2,500):
        if not any(p%d==0 for d in range(2,math.isqrt(p)+1)):
            out.append(p)
            if len(out)==n:return out
    raise ValueError("primes")

def choose(n,k):
    v=1
    for i in range(1,min(k,n-k)+1):v=v*(n-i+1)//i
    return v

def width(v):
    w=0
    while 1<<w<v:w+=1
    return w

def modes(k,theta,n):
    if 1<=k<=3:return [(theta[(i%k)*3],theta[(i%k)*3+1],theta[(i%k)*3+2]) for i in range(n)]
    p=primes(n)
    seq=[]
    for i in range(n):
        cx=1 if i%4==0 else -1 if i%4==2 else 0
        row=[]
        for j in range(3):
            if k==4:b=32<=(i*39+11*j)%64
            elif k==5:b=32<=(math.isqrt(p[i]*64**2)+11*j)%64
            elif k==6:b=64+11*j+(20*(17**i)*cx)//(16**i)>=72
            else:b=sum(map(int,bin(i+j)[2:]))%2==1
            row.append(int(b))
        seq.append(tuple(row))
    return seq

def data_bits(rows,output,start,end):
    n=end-start
    if output is None:return 3*n
    result=0
    for j in range(3):
        k=0
        for i in range(start,end):
            if rows[i][j]!=output[i][j]:k+=1
        result+=width(n+1)+width(choose(n,k))
    return result

def verify(payload):
    try:
        rows,c=payload["rows"],payload["certificate"]
        if type(rows) is not list or not 6<=len(rows)<=32:return False
        if any(type(r) is not list or len(r)!=3 or any(type(b) is not int or b not in [0,1] for b in r) for r in rows):return False
        split=c["split"]
        if type(split) is not int or not 3<=split<=len(rows)-2:return False
        checksum=hashlib.sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest()
        winners=[];best=10**9;baseline=None;count=0
        for k,name in enumerate(NAMES):
            length=3*k if 1<=k<=3 else 0
            for integer in range(1<<length):
                theta=[int(b) for b in format(integer,"0%db"%length)] if length else []
                seq=modes(k,theta,len(rows)) if k else None
                train=data_bits(rows,seq,0,split)
                hold=data_bits(rows,seq,split,len(rows))
                total=3+length+train
                row={"model":name,"theta":theta,"law_bits":3,"parameter_bits":length,
                     "training_residual_bits":train,"holdout_residual_bits":hold,"training_total_bits":total}
                if not k:baseline=row
                if total<best:best=total;winners=[]
                if total==best:winners.append(row)
                count+=1
        expected={"kind":"metadata-mdl-v1","digest":checksum,"split":split,"tested":count,
                  "minimum_bits":best,"winners":winners,"literal":baseline}
        return c==expected
    except (KeyError,ValueError,TypeError,AttributeError,IndexError):
        return False

if __name__=="__main__":
    with open(sys.argv[1],"rb") as f:
        x=f.read(131073)
    if len(x)>131072 or not verify(json.loads(x)):
        raise SystemExit("invalid")
    print("verified")
