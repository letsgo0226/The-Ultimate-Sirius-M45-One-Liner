"""Offline deterministic receipt. No client code is executed."""
import hashlib,hmac,io,json,os,runpy,stat,sys,tempfile,zipfile
from pathlib import Path
base=Path(__file__).resolve().parent
def read(path,cap):
    path=Path(path)
    if not stat.S_ISREG(path.lstat().st_mode):raise ValueError
    with path.open('rb') as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError
        data=f.read(cap+1)
    if len(data)>cap:raise ValueError
    return data

def snapshot(b):
    b=b.removeprefix(b'\xef\xbb\xbf')
    if any(x<32 and x not in [10,13] for x in b) or b'\r' in b.replace(b'\r\n',b''):raise ValueError
    return b.replace(b'\r\n',b'\n')

def bundle(a,b,receipt,key):
    result=json.loads(receipt)
    context={'version':1,'raw':[hashlib.sha256(x).hexdigest() for x in (a,b)],
             'receipt':hashlib.sha256(receipt).hexdigest(),'count':len(result['exceptions'])}
    body=json.dumps(context,sort_keys=True).encode()
    files={'context.json':body,'receipt.json':receipt}
    if key is not None:
        if len(key)!=32:raise ValueError
        files['hmac.txt']=hmac.digest(key,b'GM49\0'+body,'sha256').hex().encode()
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        for name,payload in files.items():
            info=zipfile.ZipInfo(name)
            info.create_system=3
            info.external_attr=0o600<<16
            z.writestr(info,payload)
    return out.getvalue()
def sql(a,b,receipt):
    with tempfile.TemporaryDirectory() as d:
        names=[Path(d)/str(i) for i in range(3)]
        for f,data in zip(names,[a,b,receipt]):f.write_bytes(data)
        return runpy.run_path(str(base/'customer_check.py'))['verify'](names)
def run(mode,rows,claims,target,keyfile=None):
    key=read(keyfile,32) if keyfile else None
    target=Path(target)
    raw=[read(p,250000) for p in (rows,claims)]
    a,b=map(snapshot,raw)
    if mode=='issue':
        data=runpy.run_path(str(base/'product.py'))['inspect'](a,b)
        receipt=(json.dumps(data,sort_keys=True)+'\n').encode()
    elif mode=='verify':
        supplied=read(target,2100000)
        # No extraction. Accept only the canonical uncompressed layout.
        if supplied[:4]!=b'PK\x03\x04':raise ValueError
        import struct
        offset=0
        for filename,limit in [(b'context.json',1024),(b'receipt.json',2000000)]:
            sig,ver,flags,codec,t,d,crc,n,u,k,e=struct.unpack_from('<4s5H3I2H',supplied,offset)
            if sig!=b'PK\x03\x04' or flags or codec or e or n!=u or n>limit:raise ValueError
            offset+=30
            if supplied[offset:offset+k]!=filename:raise ValueError
            offset+=k
            receipt=supplied[offset:offset+n]
            offset+=n
    else:raise ValueError
    count=sql(a,b,receipt)
    data=bundle(*raw,receipt,key)
    if mode=='verify':
        if not hmac.compare_digest(data,supplied):raise ValueError
    else:
        # Publish only a completed file. Hard link refuses even a concurrent existing target.
        with tempfile.TemporaryDirectory(dir=target.parent) as d:
            tmp=Path(d)/'staged'
            with tmp.open('xb') as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.link(tmp,target)
    return count
if __name__=='__main__':
    try:n=run(*sys.argv[1:])
    except Exception:
        print('Rejected. Check local files, schema, key and output name.',file=sys.stderr)
        sys.exit(1)
    print('Verified discrepancies:',n)
    sys.exit(2 if n else 0)
