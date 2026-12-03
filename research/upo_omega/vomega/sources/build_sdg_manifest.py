"""Bounded, retrieval-only update of official public SDG hierarchy metadata."""
import datetime,hashlib,io,json,re,urllib.request,xml.etree.ElementTree as E,zipfile
B='https://unstats.un.org'
F=B+'/sdgs/indicators/indicators-list/online'
X=B+'/sdgs/indicators/Global-Indicator-Framework-after-2026-refinement-English.xlsx'
A=B+'/SDGAPI/v1/sdg/Goal/List?includechildren=true'
def source(url,limit):
    with urllib.request.urlopen(url,timeout=45) as r:
        b=r.read(limit+1)
        if len(b)>limit:raise ValueError("source cap")
        return b,dict(url=url,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                      http_date=r.headers.get('Date'),
                      retrieved_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
def build():
    b,x=source(X,2_000_000)
    n={'x':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        def xml(f):
            if z.getinfo(f).file_size>2_000_000:raise ValueError("worksheet limit")
            return E.fromstring(z.read(f))
        ss=[''.join(t.text or '' for t in v.findall('.//x:t',n)) for v in xml('xl/sharedStrings.xml')]
        rows=xml('xl/worksheets/sheet1.xml').findall('.//x:row',n)
    G,I={},{}
    for row in rows:
        d={}
        for cell in row:
            v=cell.find('x:v',n)
            if v is not None:
                d[re.sub(r'\d+$','',cell.get('r'))]=ss[int(v.text)] if cell.get('t')=='s' else v.text
        b,c,k=(d.get(i,'').strip() for i in 'BCD')
        gm,tm,im=(re.match(r'Goal\s+(\d+)\.',b),re.match(r'(\d+\.[0-9a-z]+)\s',b),re.match(r'(\d+\.[0-9a-z]+\.\d+)\s',c))
        if gm:g=gm[1]; G[g]={}; t=None
        if tm:
            t=tm[1]
            if t.split('.')[0]!=g:raise ValueError("target parent")
            G[g][t]=[]
        if im:
            i=im[1]
            if i.rsplit('.',1)[0]!=t or i in I or not re.fullmatch(r'C\d{3}[0-9a-z]\d{2}',k):raise ValueError("indicator layout")
            G[g][t].append(i);I[i]=k
    R=[s.split('/') for s in '7.b.1/12.a.1 8.4.1/12.2.1 8.4.2/12.2.2 10.3.1/16.b.1 10.6.1/16.8.1 13.2.1/13.b.1 15.7.1/15.c.1 15.a.1/15.b.1 1.5.1/11.5.1/13.1.1 1.5.2/11.5.2 13.1.2/1.5.3/11.b.1 1.5.4/11.b.2/13.1.3 4.7.1/12.8.1/13.3.1'.split()]
    flat=[i for group in R for i in group]
    if len(set(flat))!=len(flat) or not set(flat)<=I.keys():raise ValueError("groups")
    counts=dict(goals=len(G),targets=sum(map(len,G.values())),placements=len(I),
                unique_framework_indicators=len(I)-sum(len(q)-1 for q in R),
                multi_target_groups=len(R),unique_unsd_codes=len(set(I.values())))
    if tuple(counts.values())!=(17,169,251,234,13,235):raise ValueError("review official framework change")
    raw,a=source(A,16_000_000)
    api={g['code']:{t['code']:set(i['code'] for i in t['indicators']) for t in g['targets']} for g in json.loads(raw)}
    if api!={g:{t:set(ids) for t,ids in z.items()} for g,z in G.items()}:raise ValueError("source disagreement")
    return dict(schema_version=1,framework_version='2026-03 UNSC 57 refinements (E/CN.3/2026/12 Annex I)',
                framework=F,metadata=B+'/sdgs/metadata/',metadata_repository_snapshot='2026-10-01',
                workbook=x,api_crosscheck=a,counts=counts,goal_target_indicator=G,unsd_indicator_codes=I,
                multi_target_groups=R,
                amendment_caveat='13.2.1 and 13.b.1 are grouped with amendment and have different C-codes.',
                missing_observation='Unknown is not zero; no observations are included.')
if __name__=="__main__":
    print(json.dumps(build(),sort_keys=True,separators=(',',':')))
