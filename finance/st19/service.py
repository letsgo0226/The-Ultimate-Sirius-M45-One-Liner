"""Local sample rendering. Fictional events only. Replay the complete ledger."""
import json,subprocess,runpy
from pathlib import Path
audit=runpy.run_path('audit.py')
def reconcile(batches):
    events={}
    orders={}
    for batch in batches:
        if type(batch)!=list:raise ValueError
        for row in batch:
            if type(row)!=list or len(row)!=5:raise ValueError
            eid,order,kind,currency,cents=row
            if (type(eid)!=str or not eid.strip() or order not in ('sample-A','sample-B')
                or kind not in ('PAID','REFUND') or currency!='USD' or type(cents)!=int
                or not 1<=cents<=900 or events.setdefault(eid,row)!=row):raise ValueError
            orders.setdefault(order,{})[eid]=[eid,'demo',kind,currency,cents]
    balances={}
    for order,rows in orders.items():
        process=subprocess.run(['sh','core.sh','L'],input=json.dumps(list(rows.values())).encode(),
                               capture_output=True,timeout=5)
        if process.returncode:raise ValueError
        balances[order]=int(process.stdout)
    return balances

def render(batches,raw):
    if reconcile(batches).get('sample-A')!=900:raise ValueError
    data=audit['verify'](raw)
    lines=['# Monthly allocation replay · BTC and ETH','',
           'January 2025 through November 2026 UTC · historical simulation · no orders placed.',
           '', 'The filter chose cash in 22 of 23 months. March 2025 was the sole exposure, 50% BTC. Even before costs this lost money. Cash earned zero under the model.',
           '', '|Portfolio|Cost per side (bp)|Return|Maximum drawdown magnitude|','|---|---:|---:|---:|']
    for name in ['risk','cash','half','btc','eth']:
        for fee in [0,10,30]:
            r,d=data['runs'][name+'-'+str(fee)]['summary']
            lines.append(f'|{name}|{fee}|{r/100:.2f}%|{d/100:.2f}%|')
    lines+=['','## Monthly weights at entry','','|Month|BTC|ETH|Cash|','|---|---:|---:|---:|']
    for m in data['months']:
        x,y=m['quarters']
        lines.append(f"|{m['month']}|{25*x}%|{25*y}%|{100-25*(x+y)}%|")
    return '\n'.join(lines)+'\n\nThe 15% historical filter cannot cap future losses. See README.md for conventions and counterexamples.\n'
if __name__=='__main__':
    event=['test','sample-A','PAID','USD',900]
    print(render([[event],[event]],Path('certificate.json').read_bytes()),end='')
