def verify(rows,budget,report):
    feasible=[(i,tuple(r['delta'])+(-r['cost'],)) for i,r in enumerate(rows) if r['allowed'] and r['cost']<=budget]
    front=[]
    for i,x in feasible:
        if not any(y!=x and min(a-b for a,b in zip(y,x))>=0 for j,y in feasible): front.append(i)
    return report=={'status':'synthetic','front':front,'checked':len(rows)}
