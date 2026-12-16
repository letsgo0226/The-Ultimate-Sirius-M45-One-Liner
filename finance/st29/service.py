"""Local synthetic ledger and unit economics, all amounts in USD cents."""
from pathlib import Path
import runpy
def net(sales,refunds):
    if type(sales)!=int or type(refunds)!=int or not 0<=refunds<=sales:raise ValueError
    return (sales-refunds)*900-sales*(70+300)-2000

def report():
    raw=Path('certificate.json').read_bytes()
    data=runpy.run_path('audit.py')['verify'](raw)
    ledger=runpy.run_path('../st19/service.py')['reconcile']
    a=['a','sample-A','PAID','USD',900]
    b=['b','sample-B','PAID','USD',900]
    c=['c','sample-B','REFUND','USD',900]
    balances=ledger([[a,b],[c,a,c]])
    if balances!={'sample-A':900,'sample-B':0}:raise ValueError
    lines=['# Allocation stress test · January 2025 to November 2026 UTC','',
    'Simulated monthly rebalancing. Loss limits apply to specified one-month scenarios only. No sales, transfers or trades occurred.','',
    '|Shock|Budget|Months exposed|Cost (bp)|Return|Drawdown magnitude|','|---|---|---|---|---|---|']
    for k,(plan,runs) in data['paths'].items():
        left,cap=map(int,k.split('-'))
        for fee in [0,10,30]:
            ret,loss,_=runs[str(fee)]
            lines.append(f'|{100-left//100}%|{cap//100}%|{sum(sum(w)>0 for _,w,_ in plan)}/23|{fee}|{ret/100:.2f}%|{loss/100:.2f}%|')
    lines+=['','Every rule that took exposure lost money even at zero cost. The 15% budget stayed flat because the smallest risky allocation was 50%.',
    '','## Reproducibility review service · illustrative monthly economics','',
    'A customer receives a provenance check, an independent replay and an exception report. No trading signals. At USD 9 per report, assume USD 0.70 processing allowance and USD 3 labor per order, plus USD 20 monthly overhead. Both per-order costs remain after full refunds. These are assumptions, not provider quotes. Demand and actual costs are unknown.','',
    '|Sales|Full refunds|Net USD before tax|','|---|---|---|']
    for n,r in [(0,0),(2,1),(3,0),(4,0),(5,1),(6,1),(10,2)]:
        lines.append(f'|{n}|{r}|{net(n,r)/100:.2f}|')
    return '\n'.join(lines)+'\n'
if __name__=='__main__':print(report(),end='')
