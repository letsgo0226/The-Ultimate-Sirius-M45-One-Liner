import sys, subprocess, json, wave, numpy as np
S='s=%r;print(s%%s)'; p=S%S
assert subprocess.check_output(['python3','-I','-c',p]).decode().strip()==p
g=1
for a in p.encode():g=257*g+a+1
b=[];z=g
while z>1:z,a=divmod(z-1,257);b.append(a)
assert bytes(b[::-1])==p.encode()
with wave.open(sys.argv[1]) as w:
 rate=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,w.getnchannels()).mean(axis=1)/32768
n=len(x)//(rate//30); f=np.sqrt(np.mean(x[:n*(rate//30)].reshape(n,-1)**2,axis=1)); scores=[]
for k in (1,3,5,9,15):
 y=np.convolve(f,np.ones(k)/k,mode='same'); scores.append((float(np.mean((f-y)**2)+2*np.mean(np.diff(y)**2)),k))
loss,k=min(scores); print(json.dumps(dict(quine=True,roundtrip=True,checked=len(scores),window=k,loss=loss)),flush=True)
filter=f'[0:a]showwaves=s=960x540:mode=cline:rate=30:colors=0x47BFFF|0xFFC66D,format=rgb24,split[a][b];[b]vflip[c];[a][c]blend=all_mode=screen,tmix=frames={k},scale=1920:1080,format=yuv420p[v]'
subprocess.run(['ffmpeg','-y','-v','error','-filter_complex_threads','2','-i',sys.argv[1],'-filter_complex',filter,'-map','[v]','-map','0:a','-c:v','libx264','-threads','4','-preset','ultrafast','-crf','20','-c:a','aac','-b:a','320k','-movflags','+faststart',*(['-t',sys.argv[3]] if len(sys.argv)>3 else []),sys.argv[2]],check=True)
