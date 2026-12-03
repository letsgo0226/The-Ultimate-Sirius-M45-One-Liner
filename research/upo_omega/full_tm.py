"""Offline synthetic finite-score TM extension."""
def extend(d):
    d=dict(d); rules=[r[:] for r in d['rules']]; tape=list(d['input'])+['END']; n=len(tape)
    def add(q,a,v,c,m):rules.append([q,a,v,c,m])
    add('start','END','scan31','END',-1)
    symbols=['Y','N','A','U',';','X']+[str(i) for i in range(31)]
    for best in range(32):
        q='scan'+str(best); f='mark'+str(best)
        for a in symbols:
            b=min(best,int(a)) if a.isdecimal() else best
            add(q,a,'scan'+str(b),a,-1)
            add(f,a,f,('WIN' if a.isdecimal() and int(a)==best else 'LOSE') if a.isdecimal() or a=='X' else a,1)
        add(q,'_',f,'_',1)
        add(f,'END','done','END',0)
    d.update(input=tape,rules=rules,limit=3*n+3);return d

def decode(rows,result):
    if not result['halted'] or not result['restored'] or result['end'][0]!='done':raise ValueError('incomplete')
    marks=[v for _,v in result['end'][2] if v in ('WIN','LOSE')]
    if len(marks)!=len(rows):raise ValueError('invalid output')
    return [row[0] for row,m in zip(rows,marks) if m=='WIN']
