import io,zipfile,hashlib,sys
from pathlib import Path
out=io.BytesIO()
with zipfile.ZipFile(out,'w') as z:
    files={p:Path(p).read_bytes() for p in ['START.md','CSV-Review.html','rows.csv','claims.csv','corrected.csv','customer_check.py']}
    files['SHA256SUMS']=''.join(hashlib.sha256(b).hexdigest()+'  '+n+'\n' for n,b in files.items()).encode()
    for p,b in files.items():
        info=zipfile.ZipInfo(p)
        info.create_system=3
        info.external_attr=0o600<<16
        z.writestr(info,b)
sys.stdout.buffer.write(out.getvalue())
