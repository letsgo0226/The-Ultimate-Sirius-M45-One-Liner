"""One chapter. Use --test for a temporary tone in lieu of a voice."""
import sys, subprocess as sp, wave, math, struct, importlib.util
from pathlib import Path
ch=int(sys.argv[1])
assert 1<=ch<=9
rows=Path("en.txt").read_text().splitlines()
assert len(rows)==90
test='--test' in sys.argv
model='en_US-lessac-medium'
if not test:
    module='piper_tts' if importlib.util.find_spec('piper_tts') else 'piper'
    sp.run([sys.executable,'-m',module+'.download_voices',model],check=True)
for i,line in enumerate(rows[10*(ch-1):10*ch]):
    if test:
        with wave.open('line.wav','wb') as f:
            f.setparams((1,2,16000,0,'NONE',''))
            f.writeframes(b''.join(struct.pack('<h',round(6000*math.sin(j*.17))) for j in range(8000)))
    else:
        sp.run([sys.executable,'-m',module,'-m',model,'-f','line.wav','--',line],check=True)
    with wave.open('line.wav') as f:
        if not .4<f.getnframes()/f.getframerate()<54:raise ValueError('Invalid take')
    sp.run(['ffmpeg','-v','error','-y','-i','line.wav','-af','adelay=3000:all=1,apad','-t','60','-ac','1','-ar','32000',f'take{i}.wav'],check=True)
Path('takes.txt').write_text(''.join(f"file 'take{i}.wav'\n" for i in range(10)))
out=('tone-test' if test else 'English')+f'-{ch:02}.mp4'
sp.run(['ffmpeg','-v','error','-y','-i',f'part{ch:02}.mp4','-f','concat','-safe','0','-i','takes.txt','-filter_complex','[0:a]volume=0.23[m];[m][1:a]amix=inputs=2:normalize=0,alimiter=limit=0.92[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-t','600',out],check=True)
durations=sp.check_output(['ffprobe','-v','error','-show_entries','stream=duration','-of','csv=p=0',out]).split()
assert len(durations)==2 and all(abs(float(v)-600)<.1 for v in durations)
