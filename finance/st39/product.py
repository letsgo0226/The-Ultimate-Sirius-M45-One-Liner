"""Verify up to 5,000 anonymous rows. Integer cents only."""
import re,json,sys,hashlib
def parse(raw,header):
    if len(raw)>250000:raise ValueError("size")
    lines=raw.decode('ascii').splitlines()
    if not 2<=len(lines)<=5001 or lines[0]!=header:raise ValueError('schema')
    for row in lines[1:]:
        fields=row.split(',')
        if len(fields)!=len(header.split(',')):raise ValueError('width')
        if any(not re.fullmatch('[A-Z][A-Z0-9_-]{0,23}',x) for x in fields[:-1]):raise ValueError('key')
        if not re.fullmatch('0|-?[1-9][0-9]{0,9}',fields[-1]):raise ValueError('cents')
        yield (*fields[:-1],int(fields[-1]))
def inspect(rows,claims):
    totals={}
    seen=set()
    for key,group,cents in parse(rows,'id,group,cents'):
        if key in seen:raise ValueError('duplicate id')
        seen.add(key)
        totals[group]=totals.get(group,0)+cents
    declared={}
    for group,cents in parse(claims,'group,cents'):
        if group in declared:raise ValueError('duplicate group')
        declared[group]=cents
    diff={g:[totals.get(g),declared.get(g)] for g in sorted(totals.keys()|declared.keys()) if totals.get(g)!=declared.get(g)}
    return dict(sha256=[hashlib.sha256(x).hexdigest() for x in (rows,claims)],rows=len(seen),totals=totals,exceptions=diff)
if __name__=='__main__':
    from pathlib import Path
    def read(name):
        p=Path(name)
        if not p.is_file():raise ValueError
        with p.open('rb') as f:return f.read(250001)
    _,a,b=sys.argv
    result=inspect(read(a),read(b))
    print(json.dumps(result,sort_keys=True))
    sys.exit(2 if result['exceptions'] else 0)
