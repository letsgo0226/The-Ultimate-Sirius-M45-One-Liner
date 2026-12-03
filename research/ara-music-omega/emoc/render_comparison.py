"""Render different generator traces with the same original arrangement and DSP."""
from array import array
import argparse, hashlib, json, math, random, struct, subprocess, sys, wave
from pathlib import Path
from fractions import Fraction

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/"search"))
from operators import score_events

SR=24000
SECONDS=12
N=SR*SECONDS
PROBE=["prime-sqrt/0","golden-rotation/0","complex-field/0","log-spiral/0","recursive-grammar/0"]
def f0(n):return 440*2**((n-69)/12)
def digest(b):return hashlib.sha256(b).hexdigest()

def valid(events):
    if not (1<=len(events)<=64):raise ValueError("1..64 events required")
    for row in events:
        if len(row)!=2 or type(row[0]) is not int or not 0<=row[0]<=127:
            raise ValueError("midi pitch")
        if Fraction(row[1])<=0:raise ValueError("durations must be positive")

def synth(events):
    events=tuple(events);valid(events)
    keys=array('f',[0])*N; bass=array('f',[0])*N; ah=array('f',[0])*N
    total=sum(Fraction(d) for _,d in events)
    pointer=Fraction(0); timings=[]; initial=int(.20*SR); playable=N-2*initial
    for note,ticks in events:
        left=initial+int(playable*pointer/total)
        pointer+=Fraction(ticks)
        right=initial+int(playable*pointer/total)
        timings.append((left,right,note))
        w=math.tau*f0(note)/SR
        span=max(1,right-left-1)
        for i in range(span+1):
            env=max(0,min(1,i/(.045*SR),(span-i)/(.075*SR)))
            ph=w*i
            keys[left+i]+=.18*env*(math.sin(ph)+.26*math.sin(2*ph)+.10*math.sin(3*ph))
            vib=.32*math.sin(math.tau*4.8*i/SR)
            ah[left+i]+=.082*env*(math.sin(ph+vib)+.40*math.sin(2*ph+vib)+.16*math.sin(3*ph+vib))
    for i in range(N):
        t=i/SR
        a=max(0,min(1,t/.6,(SECONDS-t)/.8))
        bass[i]=.085*a*(.80*math.sin(math.tau*f0(50)*t)+.2*math.sin(math.tau*f0(57)*t))
    return keys,bass,ah,timings

def pcm16(samples):
    result=array('h',samples)
    if sys.byteorder!="little":result.byteswap()
    return result.tobytes()

def get_audio(events,vocal):
    keys,bass,ah,timings=synth(events)
    tracks=(keys,bass,ah) if vocal else (keys,bass)
    s=sum((sum(row)**2 for row in zip(*tracks)))/N
    peak=max(abs(sum(row)) for row in zip(*tracks))
    gain=min(.115/math.sqrt(s),.82/peak) if s and peak else 1
    stems=[array('h',(round(x*gain*32767) for x in tr)) for tr in tracks]
    summed=array('h',(sum(row) for row in zip(*stems)))
    assert max(map(abs,summed))<32767 and len(summed)==N
    return [pcm16(s) for s in stems],pcm16(summed),timings,gain

def wav(path,raw):
    with wave.open(str(path),"wb") as handle:
        handle.setnchannels(1);handle.setsampwidth(2);handle.setframerate(SR);handle.writeframes(raw)
def ffmpeg(path,dst):
    encoder={"flac":["-c:a","flac"],"mp3":["-c:a","libmp3lame","-b:a","112k"]}[dst.suffix[1:]]
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",str(path),*encoder,str(dst)],check=True)
def vlq(n):
    out=[n&127];n>>=7
    while n:out.append((n&127)|128);n>>=7
    return bytes(reversed(out))
def midi(path,timings):
    # 480 PPQ at 120 bpm, round actual render onsets to nearest tick.
    assert N/SR==12
    out=bytearray(b"\0\xff\x51\x03\x07\xa1\x20\0\xc0\x00")
    last=0
    for a,b,n in timings:
        a,b=round(a*960/SR),round(b*960/SR)
        b=max(a+1,b) # encountered probes have strictly positive quantized note durations
        out+=vlq(a-last)+bytes((0x90,n,77))+vlq(b-a)+bytes((0x80,n,0))
        last=b
    out+=b'\0\xff\x2f\0'
    path.write_bytes(b"MThd"+struct.pack(">IHHH",6,0,1,480)+b"MTrk"+struct.pack(">I",len(out))+out)

def make(out,winner):
    out.mkdir(parents=True,exist_ok=False)
    candidates=list(dict.fromkeys(PROBE+[winner]))
    random.Random(652502).shuffle(candidates)
    comparison=bytearray()
    rows=[]
    for i,c in enumerate(candidates):
        score=score_events(c)
        _,mix,_,gain=get_audio(score,False)
        label=chr(65+i)
        comparison.extend(mix)
        comparison.extend(bytes(2*SR))
        rows.append({"label":label,"candidate":c,"events":list(score),
                     "pcm_sha256":digest(mix),"gain":gain})
    blind=out/"EMOC-blind-comparison.wav"
    wav(blind,bytes(comparison))
    ffmpeg(blind,out/"EMOC-blind-comparison.mp3")
    winner_score=score_events(winner)
    stems,mix,timings,gain=get_audio(winner_score,True)
    wav(out/"EMOC-bounded-winner.wav",mix)
    ffmpeg(out/"EMOC-bounded-winner.wav",out/"EMOC-bounded-winner.flac")
    ffmpeg(out/"EMOC-bounded-winner.wav",out/"EMOC-bounded-winner.mp3")
    midi(out/"EMOC-bounded-winner.mid",timings)
    for name,b in zip(("keys","pedal","wordless-voice"),stems,strict=True):wav(out/(name+".wav"),b)
    decoded=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(out/"EMOC-bounded-winner.flac"),"-f","s16le","-"])
    assert decoded==mix
    spec={"L":None,"M":list(winner_score),"H":{"pedal_notes":[50,57]},
          "R":{"normalized_window_seconds":SECONDS,"internal_event_ticks":"as scored"},
          "I":{"keys":"additive","pedal":"sine"},
          "V":{"mode":"wordless oscillator, no identity","follows_melody":True},
          "A":{"law":winner,"research_only":True},
          "X":{"sample_rate":SR,"pcm_bits":16,"channels":1,"gain":gain}}
    (out/"winner-spec.json").write_text(json.dumps(spec,ensure_ascii=False,indent=2)+"\n")
    (out/"answer-key.json").write_text(json.dumps(rows,indent=2)+"\n")
    print(json.dumps({"samples":len(rows),"clip_seconds":SECONDS,"winner":winner,"winner_pcm_sha256":digest(mix),
                      "distinct_clips":len({r["pcm_sha256"] for r in rows})},indent=2))

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--winner",required=True)
    cli.add_argument("--out",type=Path,required=True)
    a=cli.parse_args()
    make(a.out,a.winner)
