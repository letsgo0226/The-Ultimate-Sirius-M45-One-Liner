"""Illustrative monthly results in cents. No sales API."""
def net(n,r,minutes,acquisition):
    if any(type(x)!=int or x<0 for x in (n,r,minutes,acquisition)) or r>n:raise ValueError
    return 900*(n-r)-n*(70+20*minutes+acquisition)-2000
if __name__=='__main__':
    assert net(4,0,15,0)==120 and net(6,1,15,0)==280
    print('orders,refunds,minutes_per_order,acquisition_cents_per_order,net_usd')
    for minutes,acq in [(15,0),(30,0),(30,200),(45,200)]:
        for n,r in [(0,0),(4,0),(6,1),(10,1),(20,2)]:
            print(f'{n},{r},{minutes},{acq},{net(n,r,minutes,acq)/100:.2f}')
