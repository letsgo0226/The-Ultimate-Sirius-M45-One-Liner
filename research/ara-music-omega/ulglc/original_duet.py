"""Original test sonification of a discrete reflection, no third-party inputs."""
from array import array
from pathlib import Path
from struct import pack
import hashlib,json,math,subprocess,wave,sys

SR=24000; SCALE=(62,64,66,69,71,74,76); D=18; FRAMES=SR*D
pattern=(0,2,4,5,1,4,6,3,3,6,4,1,5,4,2,0)
def write_wav(p,m):
    with wave.open(str(p),"wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(m)
def tone(track, note, n0, length, volume, voice=False):
    angular=math.tau*440*2**((note-69)/12)/SR
    for i in range(min(length,FRAMES-n0)):
        t=i/SR
        env=max(0,min(1,t/.12,(length-i)/(SR*.35)))
        x=angular*i+(.25*math.sin(math.tau*5*t) if voice else 0)
        val=math.sin(x)+(.34 if voice else .18)*math.sin(2*x)+.10*math.sin(4*x)
        track[n0+i]+=volume*env*val*(1 if voice else math.exp(-t*.55))
def render(out):
    out.mkdir(exist_ok=True,parents=True)
    a,b,c=(array('f',[0])*FRAMES for _ in range(3)); n=len(SCALE)
    for j,k in enumerate(pattern):
        if not 0<=k<n or (n-1-(n-1-k))!=k: raise ValueError("involution")
        t=j+.30
        tone(a,SCALE[k],round(t*SR),int(SR*1.15),.26)
        tone(b,SCALE[n-1-k]-12,round((t+.18)*SR),int(SR*1.28),.21,True)
    tone(a,62,int(16.55*SR),int(1.4*SR),.23)
    tone(b,62,int(16.55*SR),int(1.4*SR),.16,True)
    tone(c,50,0,FRAMES,.12)
    names=('keys','wordless','pedal')
    stems=[bytearray() for _ in names]
    mix=bytearray()
    for x,y,z in zip(a,b,c):
        per=((x*.92,x*.38),(y*.36,y*.94),(z*.62,z*.62))
        cur=[tuple(round(q*32767) for q in p) for p in per]
        l,r=map(sum,zip(*cur))
        if max(abs(l),abs(r))>=32767:raise ValueError('clipping')
        for track,q in zip(stems,cur):track.extend(pack("<hh",*q))
        mix.extend(pack("<hh",l,r))
    assert len(mix)==FRAMES*4
    for name,data in zip(names,stems):write_wav(out/(name+".wav"),data)
    p=out/"Two-Banks-One-River.wav";write_wav(p,mix)
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",str(p),"-c:a","libmp3lame","-q:a","4",str(out/"Two-Banks-One-River.mp3")],check=True)
    mark={"scope":"Original mathematical demonstration; no source recordings, motifs, voices or images.",
          "seconds":D,"sample_rate":SR,"channels":2,"wav_sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
          "pcm_sha256":hashlib.sha256(mix).hexdigest()}
    (out/"verification.json").write_text(json.dumps(mark,indent=2)+"\n")
    return mark
if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("python3 original_duet.py OUTPUT_DIR")
    print(render(Path(sys.argv[1])))
