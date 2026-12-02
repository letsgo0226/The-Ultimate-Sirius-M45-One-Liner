"""Finite synthetic comparator compiled to a streaming TM; no real-world inputs."""
import json,sys

def compile_rows(rows):
    tape=[]
    for name,lawful,rights,scenarios in rows:
        if not scenarios or not all(len(s)==4 and all(type(x)==int and 0<=x<=10 for x in s) for s in scenarios):raise ValueError('invalid scores')
        tape += ['Y' if lawful is True and rights is True else 'N']
        for a,h,i,r in scenarios:tape += ['A']*a+['U']*(h+i+r)+[';']
        tape += ['|']
    rules=[]
    def add(q,a,v,c):rules.append([q,a,v,c,1])
    for flag in ('Y','N'):add('start',flag,(flag,0,0).__repr__(),flag)
    for ok in ('Y','N'):
        for total in range(31):
            for worst in range(31):
                q=repr((ok,total,worst))
                add(q,'A',repr(('N',total,worst)),'A')
                if total<30:add(q,'U',repr((ok,total+1,worst)),'U')
                add(q,';',repr((ok,0,max(total,worst))),';')
                if total==0:add(q,'|','start',str(worst) if ok=='Y' else 'X')
    return dict(start='start',blank='_',input=tape,rules=rules,limit=len(tape))

def decode(rows,result):
    if not result['restored'] or not result['halted']:raise ValueError('incomplete execution')
    scores=[v for _,v in result['end'][2] if v=='X' or v.isdecimal()]
    if len(scores)!=len(rows):raise ValueError('invalid output')
    best=min((int(v) for v in scores if v!='X'),default=None)
    return sorted(row[0] for row,v in zip(rows,scores) if v!='X' and int(v)==best)
