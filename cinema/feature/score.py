"""Deterministic 90-minute music-box suite, one movement per ten scenes."""
import numpy as np
import wave

R=32000
rng=np.random.default_rng(2112)
timbres={}
def tine(n):
    if n not in timbres:
        x=np.arange(4*R)/R
        a=2*np.pi*440*2**((n-69)/12)*x
        y=sum(w*np.sin(a*h)*np.exp(-x*d) for h,w,d in [(1,1,1.35),(1.002,.22,2.1),(2.004,.18,4),(3.015,.09,8),(5.42,.08,13)])
        y*=np.minimum(1,x*720)
        if n<55:
            y=.55*np.sin(a)*np.minimum(1,x*4)*np.exp(-.84*x)
        p=.785+.25*np.sin(n*2.4)
        timbres[n]=y[:,None]*[np.cos(p),np.sin(p)]
    return timbres[n]

chords=[(50,69,73,76),(47,74,69,66),(43,71,74,78),(45,76,73,69),(47,66,69,74),(43,71,78,81),(50,76,74,69),(45,73,76,81),(43,83,81,78),(50,76,73,74)]
with wave.open('suite.wav','wb') as f:
    f.setparams((2,2,R,0,'NONE',''))
    tail=np.zeros((5*R,2))
    for scene in range(90):
        act=scene//10
        shift=[0,-2,3,-4,-5,1,-2,3,0][act]
        bars=[20,16,24,15,12,18,24,20,16][act]
        m=np.zeros((65*R,2))
        m[:len(tail)]+=tail
        def add(start,n,vol):
            pos=int(R*start)
            y=tine(n)
            m[pos:pos+len(y)]+=y*vol
        for j in range(bars):
            if scene==89 and j>bars-3:break
            base=j*60/bars
            k=(j+scene*3)%10 if j<bars-1 else 9
            if scene==89:k=min(j,9)
            b,*notes=chords[k]
            b+=shift
            level=.68+.24*np.sin((j+scene)*.6)
            add(base,b,.36*level)
            add(base+.035,b+12,.16*level)
            if rng.random()<.78:add(base+.45,b+19,.09)
            order=[0,1,2] if not scene or scene==89 else rng.permutation(3)
            for v,u in enumerate(order):
                if scene and scene!=89 and rng.random()<[.19,.32,.11,.24,.44,.27,.14,.15,.23][act]:continue
                pitch=notes[u]+shift+(12 if act in (0,2,6,8) else 0)
                at=base+(.12+v*.254)*60/bars
                add(at,pitch,.23*level)
                add(at+.36,pitch,.034*level)
                if scene and rng.random()<.32:add(at+.19,pitch-12,.065)
        tail=m[60*R:].copy()
        if scene==89:m[54*R:60*R]*=np.linspace(1,0,6*R)[:,None]
        f.writeframes((np.tanh(m[:60*R]*1.45)*29000).astype('<i2').tobytes())
