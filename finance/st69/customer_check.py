"""Independent reconciliation of simple validated CSV exports. No vendor imports."""
import sqlite3,csv,re,json,hashlib,sys,io
from pathlib import Path
def verify(files):
    db=sqlite3.connect(':memory:')
    digests=[]
    for path,table,header in zip(files[:2],['a','b'],['id,group,cents','group,cents']):
        with Path(path).open('rb') as f:raw=f.read(250001)
        if 13 in raw.replace(bytes([13,10]),b'') or len(raw)>250000 or b'"' in raw:raise ValueError
        digests.append(hashlib.sha256(raw).hexdigest())
        rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline='')))
        keys=header.split(',')
        if not 2<=len(rows)<=5001 or rows[0]!=keys:raise ValueError
        columns=['k text primary key','g text','v integer'] if table=='a' else ['g text primary key','v integer']
        db.execute('create table '+table+'('+','.join(columns)+')')
        for fields in rows[1:]:
            if len(fields)!=len(keys) or any(not re.fullmatch('[A-Z][A-Z0-9_-]{0,23}',v) for v in fields[:-1]):raise ValueError
            n=int(fields[-1])
            if str(n)!=fields[-1] or abs(n)>=10**10:raise ValueError
            db.execute('insert into '+table+' values ('+','.join('?' for _ in keys)+')',fields)
    totals=dict(db.execute('select g,sum(v) from a group by g'))
    diff={g:[v,w] for g,v,w in db.execute('with t as (select g,sum(v) v from a group by g), u as (select g from t union select g from b) select u.g,t.v,b.v from u left join t using(g) left join b using(g) where t.v is not b.v')}
    expected=dict(sha256=digests,rows=db.execute('select count(*) from a').fetchone()[0],totals=totals,exceptions=diff)
    with Path(files[2]).open('rb') as f:
        if f.read(2000001)!=(json.dumps(expected,sort_keys=True)+'\n').encode():raise ValueError('mismatch')
    return len(diff)
if __name__=='__main__':print('Receipt verified. Discrepancies:',verify(sys.argv[1:]))
