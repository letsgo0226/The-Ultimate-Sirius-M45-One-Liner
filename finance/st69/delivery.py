"""Offline demo. Pin, trusted date and minimum epoch must come from outside the bundle."""
import base64, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
from datetime import date

def digest(b):
    return hashlib.sha256(b).hexdigest()

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':')).encode()

def check(key,record,signature):
    public=base64.b64decode(key,validate=True)
    if len(public)!=32: raise ValueError('key length')
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        (p/'key').write_bytes(bytes.fromhex('302a300506032b6570032100')+public)
        (p/'msg').write_bytes(canonical(record))
        (p/'sig').write_bytes(base64.b64decode(signature,validate=True))
        cmd='openssl pkeyutl -verify -rawin -pubin -keyform DER -inkey key -in msg -sigfile sig'
        if subprocess.run(cmd.split(),cwd=p,capture_output=True,timeout=5).returncode:
            raise ValueError('invalid signature')

def validate(doc,data,pin,day,floor):
    root=doc['root']
    if digest(base64.b64decode(root,validate=True))!=pin: raise ValueError('pin')
    policy=doc['policy']
    check(root,policy,doc['authorization'])
    epoch=policy['epoch']
    if type(epoch)!=int or epoch<floor or floor<1: raise ValueError('rollback')
    if not date.fromisoformat(policy['start'])<=day<date.fromisoformat(policy['end']):
        raise ValueError('date')
    key=policy['key']
    if key in policy['revoked'] or key==root: raise ValueError('revoked')
    record={'product':'CSV-Review-ST69','epoch':epoch,'sha256':digest(data)}
    check(key,record,doc['signature'])
    return record

def deliver(out,pin,day,floor):
    data=Path('CSV-Review-ST69.zip').read_bytes()
    doc=json.loads(Path('rotation.json').read_bytes())[-1]
    record=validate(doc,data,pin,day,floor)
    target=out/('CSV-Review-'+record['sha256']+'.zip')
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        src=Path(tmp)/'kit'
        src.write_bytes(data)
        try: os.link(src,target)
        except FileExistsError:
            if target.is_symlink() or not target.is_file() or target.read_bytes()!=data:
                raise ValueError('destination conflict')
    return record

if __name__=='__main__':
    _,directory,pin,day,floor=sys.argv
    print(canonical(deliver(Path(directory),pin,date.fromisoformat(day),int(floor))).decode())
