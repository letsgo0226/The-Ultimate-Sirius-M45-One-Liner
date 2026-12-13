"""Make the feature or just the 36-second motif reel. All paths relative to this folder."""
import concurrent.futures as cf
import hashlib, json, subprocess as sp, sys
from pathlib import Path
import motif

def run(*args):
    sp.run(list(map(str,args)),check=True)

def patch(k):
    n=motif.shots[k][0]
    chapter=(n-1)//10+1
    start=(n-1)%10*60
    graph=(f'[1:v]scale=1280:720,setpts=PTS-STARTPTS+{start}/TB[clip];'
           f'[0:v][clip]overlay=eof_action=pass:repeatlast=0:enable=gte(t\\,{start})*lt(t\\,{start+12})[v]')
    run('ffmpeg','-v','error','-xerror','-y','-threads',2,'-i',f'part{chapter:02}.mp4',
        '-ss',12*k,'-t',12,'-i','out/Jane-Eyre-2112.mp4','-filter_complex_threads',1,
        '-filter_complex',graph,'-map','[v]','-an','-c:v','libx264','-preset','veryfast',
        '-threads',2,'-crf',17,'-pix_fmt','yuv420p',f'edit{chapter:02}.mp4')
    return chapter

def assemble():
    with cf.ThreadPoolExecutor(3) as pool:
        changed=set(pool.map(patch,range(len(motif.shots))))
    with open('cuts.txt','w') as f:
        for n in range(1,10):
            source=('edit' if n in changed else 'part')+f'{n:02}.mp4'
            print(f"file '{source}'\nduration 600",file=f)
    run('ffmpeg','-v','error','-xerror','-y','-f','concat','-safe',0,'-i','cuts.txt','-i','suite.m4a',
        '-map','0:v','-map','1:a','-c','copy','-movflags','+faststart','-t',5400,'out/Yesterday-2112-Cut.mp4')

def verify(video,duration,width):
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))
    v,a=info['streams']
    if (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))!=('h264',width,width*9//16,'24/1',24*duration):
        raise ValueError('Bad picture format')
    if a['codec_name']!='aac' or a['channels']!=2 or any(abs(float(s['duration'])-duration)>.045 for s in (v,a)):
        raise ValueError('Sound or duration mismatch')
    run('ffmpeg','-threads',4,'-v','error','-xerror','-i',video,'-f','null','-')
    print(video,duration,'seconds verified',flush=True)

def sample(file,second):
    import numpy as np
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ss',str(second),'-i',file,
        '-frames:v','1','-s','160x90','-pix_fmt','gray','-f','rawvideo','-']),np.uint8).astype(float)

def validate(full):
    files=['Jane-Eyre-2112.mp4','links.json','frames.jpg']
    verify('out/'+files[0],36,1920)
    if full:
        files.append('Yesterday-2112-Cut.mp4')
        movie='out/'+files[-1]
        verify(movie,5400,1280)
        for k,(n,*_) in enumerate(motif.shots):
            for t in (2,7,10):
                diff=abs(sample(movie,(n-1)*60+t)-sample('out/'+files[0],12*k+t)).mean()
                if diff>4:raise ValueError(f'Shot mismatch {n} at {t}: {diff}')
            original=f'part{(n-1)//10+1:02}.mp4'
            if abs(sample(movie,(n-1)*60+14)-sample(original,(n-1)%10*60+14)).mean()>4:
                raise ValueError('Return cut mismatch')
    with open('out/SHA256SUMS','w') as f:
        for name in files:
            print(hashlib.sha256(Path('out',name).read_bytes()).hexdigest(),name,sep='  ',file=f)

if __name__=='__main__':
    full='--feature' in sys.argv
    motif.check()
    run(sys.executable,'score.py')
    run(sys.executable,'motif.py','still')
    motif.render()
    if full:
        run('ffmpeg','-v','error','-y','-i','suite.wav','-c:a','aac','-b:a','96k','suite.m4a')
        for i in range(1,10):run(sys.executable,'film.py',i)
        assemble()
    validate(full)
