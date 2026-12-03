"""Bounded byte-Turing VM with canonical finite machine validation."""
BLANK=256
MAX_LIMIT=4096

def machine_rules(machine):
    expected={"schema","q0","blank","separator","final","states","rules"}
    if (type(machine) is not dict or set(machine)!=expected or machine["schema"]!="upo-byte-tm/1"
        or machine["blank"]!=256 or machine["separator"]!=257 or machine["final"]!=["HALT","REJECT"]):
        raise ValueError("machine schema")
    states=machine["states"]
    if (type(states) is not list or len(states)>128 or
        any(type(s) is not str or not 1<=len(s)<=32 for s in states)
        or set(machine["final"]+[machine["q0"]])-set(states) or len(set(states))!=len(states)):
        raise ValueError("states")
    names=set(states); table={}
    if type(machine["rules"]) is not list or len(machine["rules"])>33024:
        raise ValueError("rule cap")
    for row in machine["rules"]:
        if type(row) is not list or len(row)!=5:raise ValueError("rule")
        q,x,r,y,d=row
        if (type(q) is not str or type(r) is not str or q not in names or r not in names
            or q in machine["final"] or type(x) is not int or not 0<=x<=257
            or type(y) is not int or not 0<=y<=257 or type(d) is not int or d not in (-1,0,1)
            or (q,x) in table):
            raise ValueError("rule value or duplicate")
        table[q,x]=(r,y,d)
    return table

def run(machine, initial, limit, *, validated=None):
    if type(initial) not in (tuple,list) or len(initial)>128 or any(
            type(x) is not int or not 0<=x<=257 for x in initial):
        raise ValueError("initial tape")
    if type(limit) is not int or not 0<=limit<=MAX_LIMIT:raise ValueError("step cap")
    table=machine_rules(machine) if validated is None else validated
    tape={i:x for i,x in enumerate(initial) if x!=BLANK}
    q=machine["q0"];h=0;log=[]
    while len(log)<limit and q not in machine["final"]:
        x=tape.get(h,BLANK);row=table.get((q,x))
        if row is None:break
        r,y,d=row
        log.append([q,h,x,r,y,d])
        if y==BLANK:tape.pop(h,None)
        else:tape[h]=y
        q=r;h+=d
    status=q if q in machine["final"] else "STEP_LIMIT" if len(log)==limit else "NO_TRANSITION"
    return {"status":status,"head":h,"tape":[[k,v] for k,v in sorted(tape.items())],"steps":len(log),"trace":log}

def rollback(machine, result):
    """Reverse a local trace, validating each event against the declared machine."""
    table=machine_rules(machine); tape=dict(result["tape"]); h=result["head"]
    trace=result["trace"]
    if len(trace)!=result["steps"] or len(trace)>MAX_LIMIT:raise ValueError("trace length")
    q=result["status"] if trace==[] else trace[-1][3]
    if trace==[]:q=machine["q0"]
    for old,head,x,nxt,y,d in reversed(trace):
        if (h!=head+d or q!=nxt or tape.get(head,BLANK)!=y or table.get((old,x))!=(nxt,y,d)):
            raise ValueError("bad reverse event")
        if x==BLANK:tape.pop(head,None)
        else:tape[head]=x
        h=head;q=old
    if h!=0 or q!=machine["q0"]:raise ValueError("bad origin")
    return sorted(tape.items())
