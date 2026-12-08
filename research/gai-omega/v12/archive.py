import base64,hashlib,json,zlib,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def pack(h,read):
 blobs={}
 for c,m in h.items():
  for p,k in m.items():
   if k not in blobs:
    b=read(c,p)
    if sha(b)!=k:raise ValueError('source digest')
    blobs[k]=base64.b64encode(zlib.compress(b,9)).decode()
 return canon(dict(history=h,blobs=blobs))
def verify(raw,h):
 a=json.loads(raw)
 if set(a)!={'history','blobs'} or a['history']!=h:raise ValueError('manifest')
 keys={k for m in h.values() for k in m.values()}
 if set(a['blobs'])!=keys:raise ValueError('blob set')
 out={}
 for k,v in a['blobs'].items():
  b=zlib.decompress(base64.b64decode(v,validate=True))
  if sha(b)!=k:raise ValueError('digest')
  out[k]=b
 return out
if __name__=='__main__':
 mode,manifest,archive=sys.argv[1:]
 h=json.loads(Path(manifest).read_text())
 assert len(h)==53 and sum(map(len,h.values()))==1409
 p=Path(archive)
 if mode=='pack':
  import subprocess
  p.write_bytes(pack(h,lambda c,p:subprocess.check_output(['git','show',c+':'+p],timeout=20)))
 elif mode=='verify':
  raw=p.read_bytes();out=verify(raw,h)
  for c,m in h.items():
   assert {p:sha(out[k]) for p,k in m.items()}==m
  assert pack(h,lambda c,p:out[h[c][p]])==raw
  a=json.loads(raw);k=next(iter(a['blobs']))
  for bad in [dict(a,blobs={x:y for x,y in a['blobs'].items() if x!=k}),dict(a,blobs=dict(a['blobs'],**{k:base64.b64encode(zlib.compress(b'bad')).decode()})),dict(a,history={})]:
   try:verify(canon(bad),h)
   except ValueError:pass
   else:raise AssertionError('accepted invalid archive')
  print('PASS: 53 offline snapshots, 1409 entries,',len(out),'unique blobs, 3 counterexamples, exact archive repack')
 else:raise ValueError('mode')
