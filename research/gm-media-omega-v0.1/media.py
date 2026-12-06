import argparse, math, random, struct, wave, subprocess, sys, json, shutil
from pathlib import Path
def generate(out, seed=42, beats=8):
    if not 1 <= beats <= 32: raise ValueError("beats must be 1..32")
    out=Path(out); out.mkdir(parents=True, exist_ok=False)
    rng=random.Random(seed)
    rate=24000; fps=24; step=rate//2; width=160; height=90
    notes=[rng.choice([60,62,64,67,69]) for _ in range(beats)]
    samples=[]
    for note in notes:
        f=440*2**((note-69)/12)
        for i in range(step):
            t=i/rate; env=min(1,i/240,(step-1-i)/1200)
            samples.append(int(10000*env*(math.sin(2*math.pi*f*t)+.25*math.sin(4*math.pi*f*t))))
    with wave.open(str(out/'music.wav'),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','not compressed'))
        w.writeframes(struct.pack('<'+'h'*len(samples),*samples))
    frames=beats*12
    for k in range(frames):
        a=samples[k*1000:(k+1)*1000]
        rms=math.sqrt(sum(v*v for v in a)/len(a))/32768
        radius=8+int(90*rms)
        pixels=bytearray()
        for y in range(height):
            for x in range(width):
                d=(x-width//2)**2+(y-height//2)**2
                pixels.extend((220,170,70) if abs(d-radius**2)<radius*3 else (12,25,(x+k)%100))
        (out/f'frame{k:04d}.ppm').write_bytes(f'P6\n{width} {height}\n255\n'.encode()+pixels)
    q="s=%r;print(s%%s)"; p=q%q
    assert subprocess.check_output([sys.executable,'-I','-c',p]).decode().strip()==p
    g=1
    for b in p.encode(): g=257*g+b+1
    z=g; decoded=[]
    while z>1: z,b=divmod(z-1,257); decoded.append(b)
    assert z==1 and bytes(reversed(decoded))==p.encode()
    report=dict(seed=seed,notes=notes,frames=frames,fps=fps,samples=len(samples),rate=rate,quine_kernel=True,godel_hex=hex(g))
    (out/'manifest.json').write_text(json.dumps(report,indent=2))
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('out'); p.add_argument('--seed',type=int,default=42); p.add_argument('--beats',type=int,default=8); p.add_argument('--mp4',action='store_true'); a=p.parse_args()
    generate(a.out,a.seed,a.beats)
    if a.mp4:
        if not shutil.which('ffmpeg'): raise SystemExit('FFmpeg required for MP4')
        subprocess.run(['ffmpeg','-n','-v','error','-framerate','24','-i',str(Path(a.out)/'frame%04d.ppm'),'-i',str(Path(a.out)/'music.wav'),'-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',str(Path(a.out)/'video.mp4')],check=True)
