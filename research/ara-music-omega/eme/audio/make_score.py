"""Resolve an original music score from bounded prime-root phasor samples."""
import argparse
import cmath
from fractions import Fraction as F
import json
import math
from pathlib import Path

def primes(n):
    out=[]
    p=2
    while len(out)<n:
        if all(p%q for q in out if q*q<=p):
            out.append(p)
        p+=1
    return out

def phase(t,ps):
    return sum(2.0**-k*cmath.exp(2j*math.pi*math.sqrt(p)*float(t))
               for k,p in enumerate(ps,1))

def clip(x):
    return min(1.,max(0.,(x+1.)/2))

def pick(vec,x):
    return vec[min(len(vec)-1,int(clip(x)*len(vec)))]

VERSE=[
 [("Cold","k","OU","ld"),("stones","st","OU","nz"),("hold","h","OU","ld"),("heat","h","EE","t")],
 [("Blue","bl","OO",""),("bells","b","EH","lz"),("mark","m","AH","rk"),("time","t","AI","m")],
 [("Each","", "EE","ch"),("wave","w","EI","v"),("turns","t","ER","nz"),("home","h","OU","m")],
 [("None","n","UH","n"),("stay","st","EI",""),("the","dh","UH",""),("same","s","EI","m")]
]
CHORUS=[
 [("Let","l","EH","t"),("bright","br","AI","t"),("rings","r","IH","ngz"),("sing","s","IH","ng")],
 [("Spill","sp","IH","l"),("their","dh","EH","r"),("gold","g","OU","ld"),("light","l","AI","t")],
 [("Bring","br","IH","ng"),("lost","l","AW","st"),("notes","n","OU","ts"),("back","b","AE","k")],
 [("Set","s","EH","t"),("them","dh","EH","m"),("in","", "IH","n"),("flight","fl","AI","t")]
]
PROGS=[
 ["C#m7","Amaj7","Eadd9","B"], ["Amaj7","Eadd9","F#m7","B"],
 ["Eadd9","B","C#m7","Amaj7"], ["C#m7","F#m7","Amaj7","B"]
]
VOICINGS={
 "Eadd9":[40,47,56,59,66], "B":[47,54,59,63,66], "C#m7":[49,56,59,64,68],
 "Amaj7":[45,52,56,61,64], "F#m7":[42,49,57,61,64]
}
SCALES=[64,66,68,69,71,73,75,76,78,80,81,83]

def make(n=16,ablate=False):
    ps=primes(n)
    t=lambda i:F(i,11)+F(1,19)
    z=lambda i:0j if ablate else phase(t(i),ps)
    # The progression is chosen in section pairs; the outro resolves to tonic.
    bars=[]; notes=[]; gains=[]; audit=[]
    for bar in range(14):
        sec=bar//4
        za,zb=z(9*sec),z(9*bar+1)
        prog=pick(PROGS, za.real)
        harmony="Eadd9" if bar==13 else prog[bar%4]
        voice=VOICINGS[harmony]
        grid=pick([[0,2,4,6],[0,1,3,4,6],[0,1,2,4,5,6,7]],zb.imag)
        vel=round(1000*(.76+.41*clip(zb.real)))
        bass_span=pick([1.4,1.7,2.1,2.4],zb.real)
        bars.append(dict(chord=harmony,voicing=voice,keyboard_steps=grid,velocity_milli=vel,bass_span=bass_span))
        audit.append(dict(bar=bar,t=str(t(9*bar+1)),real=round(zb.real,12),imag=round(zb.imag,12),
                          progression_index=PROGS.index(prog),section_sample_time=str(t(9*sec))))
    sung={**dict(enumerate(VERSE,2)),**dict(enumerate(CHORUS,7)),11:CHORUS[0],12:CHORUS[3]}
    for bar,words in sung.items():
        chord=bars[bar]["voicing"]
        for idx,(word,onset,nucleus,coda) in enumerate(words):
            zz=z(9*bar+idx+2)
            # First/last notes chord tones; central notes may use adjacent scale tones.
            pool=[p for p in SCALES if p%12 in {x%12 for x in chord}] if idx in (0,3) else SCALES
            lo,hi=(67,82) if bar>=7 else (64,76)
            pool=[p for p in pool if lo<=p<=hi]
            ph=pick(pool,zz.real)
            if idx==3 and bar in (3,5,9,10,12):
                target=74 if bar>=7 else 69
                near=sorted(pool,key=lambda p:(abs(p-target),p))[:min(3,len(pool))]
                ph=pick(sorted(near),zz.real)
            duration=pick([1.57,1.73,1.87,1.96],zz.imag)
            strength=round(1000*(.78+.34*clip(zz.real)))
            notes.append(dict(step=8*bar+2*idx,dur_steps=duration,pitch=ph,word=word,onset=onset,vowel=nucleus,coda=coda,
                              velocity_milli=strength,eme_t=str(t(9*bar+idx+2))))
    harms={}
    for event in notes:
        bar=event["step"]//8
        if bar>=7 and (event["step"]%8 in (0,6) or z(9*bar+7).imag>.37):
            pitch=event["pitch"]
            opts=[p for p in range(max(55,pitch-8),pitch-2) if p%12 in {x%12 for x in bars[bar]["voicing"]}]
            if opts:
                harms[str(event["step"])]=pick(opts,z(9*bar+6+event["step"]%8//2).imag)
    return {
      "L":{"language":"en","title":"The Bell Between Waves","verse":[" ".join(w[0] for w in line) for line in VERSE],
           "chorus":[" ".join(w[0] for w in line) for line in CHORUS]},
      "M":{"lead":notes},"H":{"bars":bars},
      "R":{"bpm":126,"beats_per_bar":4,"steps_per_beat":2,"subdivision_swing_parts":[0,3,0,3,0,3,0,3],"subdivision_swing_denominator":100},
      "I":{"keys":"additive felt/bell","bass":"layered sine with octave","drums":"synthetic kick, snare, hats",
           "vocals":"identity-free additive formant synthesis"},
      "V":{"voices":["lead","derived chord-tone harmony"],"harmony_by_step":harms,"vibrato_cents":19,"vibrato_hz_parts":[48,10],"voice_identity":"none"},
      "A":{"intro_bars":[0,1],"instrumental_break_bar":6,"outro_bar":13,"bars":14,"tail_milliseconds":540,
           "pitch_a4_hz":440,"eme":{"N":n,"primes":ps,"weight":"2^-k, k starts at 1",
           "phase":"2*pi*sqrt(p_k)*t","time":"i/11+1/19 (dimensionless grid, distinct from audio seconds)",
           "precision":"IEEE binary64, CPython cmath; rounded trace not used for decisions","ablation":ablate,"bar_trace":audit}},
      "X":{"sample_rate":32000,"sample_bits":16,"pan_percent":{"keys":-29,"bass":0,"drums":16,"lead":-4,"harmony":36},
           "peak_target_milli_fs":800,"seed":314159,"gain":"linear PCM peak normalization"}
    }

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--n",type=int,choices=range(1,65),default=16)
    p.add_argument("--ablate",action="store_true"); p.add_argument("--out",type=Path,default=Path(__file__).with_name("score.json"))
    a=p.parse_args()
    a.out.write_text(json.dumps(make(a.n,a.ablate),sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n",encoding="utf8")
