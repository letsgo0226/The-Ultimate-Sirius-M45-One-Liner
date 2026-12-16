from pathlib import Path
from zipfile import ZipFile,ZipInfo
import hashlib
with ZipFile('CSV-Review-ST49.zip','w') as z:
    entries=[]
    def add(name,b):
        info=ZipInfo(name)
        info.create_system=3
        info.external_attr=0o600<<16
        z.writestr(info,b)
    for name in 'START.md product.py customer_check.py delivery.py kit_tests.py rows.csv claims.csv corrected.csv sample.zip'.split():
        b=Path(name).read_bytes()
        add(name,b)
        entries.append(hashlib.sha256(b).hexdigest()+'  '+name+'\n')
    add('SHA256SUMS',''.join(entries).encode())
