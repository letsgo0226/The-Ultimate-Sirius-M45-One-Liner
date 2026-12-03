"""Offline original synthetic-vocal reference renderer. See README.md."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import wave

import numpy as np


VOWELS = {
    "EE":(285,2290,2910), "IH":(415,1990,2570), "EH":(530,1840,2480), "AE":(660,1730,2500),
    "AH":(710,1260,2570), "AW":(530,880,2420), "UH":(475,1380,2500), "OO":(315,810,2280),
    "ER":(465,1360,1720), "MM":(270,1050,2280)
}
DIPHTHONG = {"AI":("AH","EE"), "OU":("AW","OO"), "AU":("AH","OO"), "EI":("EH","EE")}

def amp(t, attack, release):
    return np.minimum(np.clip(t/attack,0,1),np.clip((t[-1]-t)/release,0,1))

def hz(midi, a4):
    return a4*2**((midi-69)/12)

def frac(s):
    return s[0]/s[1]

def noise_band(rng,n,lo,hi,sr):
    if n < 2:
        return np.zeros(n)
    f = np.fft.rfftfreq(n,1/sr)
    filters = 1/((1+(lo/np.maximum(f,1))**8)*(1+(f/hi)**8))
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*filters,n)
    return y/(np.std(y)+1e-12)

def consonant(label,n,sr,rng,phase,coda=False):
    if not label or n < 2:
        return np.zeros(n)
    t=np.arange(n)/sr
    if any(s in label for s in ("s","z","th","sh","f","v","dh")):
        out=.17*noise_band(rng,n,2600 if "s" in label else 1100,6800,sr)
        if "z" in label or "v" in label or "dh" in label:
            out += .22*np.sin(phase)
    elif label[0] in "pbt dkgc".replace(" ",""):
        out=.22*noise_band(rng,n,1050,6000,sr)*np.exp(-t/.017)
        if coda:
            out=out[::-1]
    elif label=="h":
        out=.10*noise_band(rng,n,750,3600,sr)
    else:
        # Approximant and nasal substitutes; low passed and voiced.
        out=.38*np.sin(phase)+.11*np.sin(2*phase)*("r" not in label)
    return out*amp(t,.007,.012)

def syllable(event,n,score,rng,harmony=False):
    sr=score["X"]["sample_rate"]
    t=np.arange(n)/sr
    f=hz(event["pitch"],score["A"]["pitch_a4_hz"])
    onset=(.026+.011*len(event["onset"])) if not harmony else .015
    coda=(.018+.009*len(event["coda"])) if not harmony else .020
    n1,n2=round(onset*sr),round(coda*sr)
    vdelay=np.clip((t-.085)/.10,0,1)
    vib=score["V"]["vibrato_cents"]*vdelay*np.sin(2*np.pi*frac(score["V"]["vibrato_hz_parts"])*t)
    fcurve=f*np.exp2((vib-34*np.exp(-t/.041))/1200)
    phase=np.cumsum(2*np.pi*fcurve/sr)
    vowel=(("OO","OO") if harmony else DIPHTHONG.get(event["vowel"],(event["vowel"],)*2))
    a,b=(VOWELS[k] for k in vowel)
    shift=np.clip((t-.63*t[-1])/(.27*t[-1]),0,1)
    osc=np.zeros(n)
    for h in range(1,min(31,int(6500/f))):
        # Gaussian formant windows on a harmonic source with spectral tilt.
        fh = h*fcurve
        boost=sum(g*np.exp(-.5*((fh-(x+(y-x)*shift))/bw)**2)
                  for x,y,bw,g in zip(a,b,(110,160,220),(2.8,2.2,1.5)))
        osc+=(.17+boost)*np.sin(h*phase + .08*h)/h**.84
    osc += .030*noise_band(rng,n,850,5300,sr)
    env=amp(t,.025,.052)
    env[:n1]*=np.linspace(0,1,n1)
    env[-n2:]*=np.linspace(1,0,n2)
    out=osc*env/(np.max(np.abs(osc))+1e-12)
    if not harmony:
        out[:n1] += consonant(event["onset"],n1,sr,rng,phase[:n1])
        out[-n2:] += consonant(event["coda"],n2,sr,rng,phase[-n2:],coda=True)
    return out

def keyboard(f,t,color):
    partials=((1,.84,.63),(2,.30,.31),(3,.15,.24),(4,.08,.15),(7.03,.046,.088)) if color=="felt" else ((1,.72,.38),(2.01,.28,.31),(3.02,.13,.22),(5.4,.06,.15))
    return amp(t,.010,.095)*sum(a*np.cos(2*np.pi*k*f*t)*np.exp(-t/dec) for k,a,dec in partials)

def vlq(n):
    result=[n&127]
    while n>>7:
        n>>=7
        result.insert(0,(n&127)|128)
    return bytes(result)

def meta(kind,data):
    return bytes([0xff,kind])+vlq(len(data))+data

def midi_track(events):
    track=bytearray()
    last=0
    for t,seq,msg in sorted(events):
        track+=vlq(t-last)+msg
        last=t
    track+=b"\x00\xff\x2f\x00"
    return b"MTrk"+len(track).to_bytes(4,"big")+track

def write_midi(path,score,events):
    bpm=score["R"]["bpm"]
    tracks=[midi_track([(0,0,meta(0x51,round(60_000_000/bpm).to_bytes(3,"big"))),(0,1,meta(3,b"The Bell Between Waves"))])]
    for name,(ch,program) in {"keys":(0,4),"bass":(1,33),"drums":(9,None),"lead":(2,54),"harmony":(3,53)}.items():
        data=[(0,-3,meta(3,name.encode()))]
        if program is not None:
            data.append((0,-2,bytes([0xc0|ch,program])))
        for start,duration,pitch,vel in events[name]:
            data.extend([(round(start*480),0,bytes((0x90|ch,pitch,vel))),
                         (round((start+duration)*480),-1,bytes((0x80|ch,pitch,0)))])
        if name=="lead":
            data.extend((ev["step"]*240,-2,meta(5,ev["word"].encode())) for ev in score["M"]["lead"])
        tracks.append(midi_track(data))
    path.write_bytes(b"MThd"+struct.pack(">IHHH",6,1,len(tracks),480)+b"".join(tracks))

def write_wav(path,a,sr):
    samples=np.rint(a*32767).astype("<i2")
    with wave.open(str(path),"wb") as f:
        f.setparams((2,2,sr,len(samples),"NONE","not compressed"))
        f.writeframes(samples.tobytes())
    return samples

def render(score, out, pcm_only=False):
    sr=score["X"]["sample_rate"]; bpm=score["R"]["bpm"]; beat=60/bpm
    spb=score["R"]["steps_per_beat"]
    nb=score["A"]["bars"]
    grid=score["R"]["beats_per_bar"]*spb
    seconds=nb*grid*beat/spb + score["A"]["tail_milliseconds"]/1000
    length=round(seconds*sr)
    rng=np.random.default_rng(score["X"]["seed"])
    stems={n:np.zeros(length) for n in ("keys","bass","drums","lead","harmony")}
    events={n:[] for n in stems}
    a4=score["A"]["pitch_a4_hz"]
    def put(name,step,span,pitch,v,synth):
        start=step+score["R"]["subdivision_swing_parts"][step%grid]/score["R"]["subdivision_swing_denominator"]
        i=round(start*beat/spb*sr)
        n=min(round(span*beat/spb*sr),length-i)
        t=np.arange(n)/sr
        stems[name][i:i+n]+=v*synth(t)
        events[name].append((start/spb,span/spb,pitch,max(1,min(127,round(53+75*v)))))
    for bar,d in enumerate(score["H"]["bars"]):
        step=bar*grid
        chord=d["voicing"]
        for j,sub in enumerate(d["keyboard_steps"]):
            k=1+((j+(bar>=7))%(len(chord)-1))
            ph=chord[k]+12*(j in (2,5))
            put("keys",step+sub,2.15,ph,(.20 if j%3==0 else .13)*d["velocity_milli"]/1000,
                 lambda t,f=hz(ph,a4),color="bell" if j in (2,5) else "felt":keyboard(f,t,color))
        for j,(st,span,pitch) in enumerate(((0,d["bass_span"],chord[0]),(3,1,chord[0]+12),(4,1.7,chord[1]-12),(6,1.5,chord[0]))):
            put("bass",step+st,span,pitch,.23 if j in (0,2) else .13,
                lambda t,f=hz(pitch,a4):amp(t,.011,.06)*np.exp(-t*.8)*(.9*np.sin(2*np.pi*f*t)+.22*np.sin(4*np.pi*f*t)))
        if bar!=score["A"]["outro_bar"]:
            for st in ((0,3,4) if bar>=2 else (0,4)):
                put("drums",step+st,.9,36,.25,lambda t: amp(t,.004,.03)*np.exp(-t*15)*np.sin(2*np.pi*(47*t+4.2*(1-np.exp(-t/.028)))))
            for st in (2,6):
                put("drums",step+st,.75,38,.100,lambda t:amp(t,.002,.027)*np.exp(-t*21)*(.62*noise_band(rng,len(t),800,5800,sr)+.19*np.sin(t*2*np.pi*177)))
            for st in d["keyboard_steps"]:
                put("drums",step+st,.32,42,(.069 if st%2 else .040)*d["velocity_milli"]/1000,lambda t:amp(t,.001,.018)*np.exp(-t*35)*noise_band(rng,len(t),4900,12200,sr))
    for e in score["M"]["lead"]:
        put("lead",e["step"],e["dur_steps"]-.11,e["pitch"],.41*e["velocity_milli"]/1000,lambda t,e=e:syllable(e,len(t),score,rng))
        if str(e["step"]) in score["V"]["harmony_by_step"]:
            h = {**e,"pitch":score["V"]["harmony_by_step"][str(e["step"])]}
            put("harmony",h["step"],h["dur_steps"]-.15,h["pitch"],.21,lambda t,h=h:syllable(h,len(t),score,rng,True))
    stereo={}
    for name,s in stems.items():
        a=(score["X"]["pan_percent"][name]/100+1)*np.pi/4
        pair=np.column_stack((s*np.cos(a),s*np.sin(a)))
        if name in ("keys","lead","harmony"):
            for milliseconds,gain in ((39,.115),(77,.066)):
                delay=round(milliseconds*sr/1000)
                pair[delay:]+=gain*pair[:-delay,::-1].copy()
        tail_frames=round(.18*sr)
        pair[-tail_frames:]*=np.linspace(1,0,tail_frames)[:,None]
        stereo[name]=pair
    out.mkdir(parents=True,exist_ok=True)
    dir_=out/"stems"; dir_.mkdir(exist_ok=True)
    mix=sum(stereo.values())
    gain=(score["X"]["peak_target_milli_fs"]/1000)/np.max(np.abs(mix))
    pcm_stems=[write_wav(dir_/(name+".wav"),s*gain,sr) for name,s in stereo.items()]
    # Guarantee the exported stems sum exactly to the PCM mix.
    summed=np.sum(pcm_stems,axis=0,dtype=np.int32)
    if not np.max(np.abs(summed))<32767:
        raise ValueError("clipping")
    mix=write_wav(out/"the_bell_between_waves.wav",summed/32767,sr)
    assert np.array_equal(mix,summed)
    inst=summed-pcm_stems[3].astype(np.int32)-pcm_stems[4].astype(np.int32)
    assert np.max(np.abs(inst)) < 32767
    write_wav(out/"the_bell_between_waves_instrumental.wav",inst/32767,sr)
    write_midi(out/"the_bell_between_waves.mid",score,events)
    if not pcm_only:
        for ext,options in (("flac",["-c:a","flac"]),("mp3",["-c:a","libmp3lame","-q:a","2"])):
            subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-i",str(out/"the_bell_between_waves.wav"),*options,
                            str(out/f"the_bell_between_waves.{ext}")],check=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--score",type=Path,default=Path(__file__).with_name("score.json"))
    p.add_argument("--out",type=Path,default=Path("exports"))
    p.add_argument("--pcm-only",action="store_true")
    opt=p.parse_args()
    render(json.loads(opt.score.read_text()),opt.out,opt.pcm_only)
