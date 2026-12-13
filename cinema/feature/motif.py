"""Original cut-paper interludes. Run from cinema/feature with Python 3.10+."""
import math, random, json, subprocess as sp, sys, hashlib, wave
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W,H=1920,1080
out=Path('out')
out.mkdir(exist_ok=True)
dark='#121727'
cream='#fff2d2'
gold='#f5c77d'
shots=[
(39,'I    /    THE BOOKMARK','一定','must',[
('Must you stay if you love someone?','愛一個人，就一定會留下來嗎？'),
('When Jane left Rochester, did she still love him?','簡愛離開羅徹斯特那天，還愛他嗎？'),
('She did. I cut out the word “must.”','還愛。我只剪下兩個字。「一定」。')]),
(68,'II    /    THE REVERSE','印出來','print',[
('You let me read your story.','你讓我讀了你的故事。'),
('Does that mean I can publish it?','我就可以把它印出來嗎？'),
('I took out the drawing. I’d only asked to look.','我取下那張畫。我只問過能不能看。')]),
(76,'III    /    THE HEARING','孩子','child',[
('I love my country.','我愛我的國家。'),
('Must I hate another country’s children to prove it?','難道我得恨別國的孩子，才能證明嗎？'),
('Please sit. Let me tell you why we want to go home.','請坐。讓我說說我們為什麼想回家。')])]
def check():
    zh=Path('story.txt').read_text().splitlines()
    en=Path('en.txt').read_text().splitlines()
    if len(zh)!=90 or len(en)!=90:raise ValueError('Expected 90 scenes')
    if '39 68 ' not in Path('pairs.txt').read_text():raise ValueError('Missing bookmark link')
    links=[]
    for n,title,z,e,subs in shots:
        if z not in zh[n-1] or e not in en[n-1].lower():raise ValueError(f'Script drift in scene {n}')
        links.append(dict(scene=n,title=title,seconds=(n-1)*60,source=zh[n-1],voice=en[n-1],adaptation=subs))
    return links

@lru_cache(None)
def font(size,face='Serif'):
    if face=='tc':return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',size,index=3)
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+face+'.ttf',size)

def text(d,xy,s,n,c=cream,face='Serif'):
    d.text(xy,s,font=font(n,face),fill=c,anchor='mm')

def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

@lru_cache(3)
def world(k):
    r=random.Random(32+k)
    y,x=np.mgrid[0:H:3,0:W:3]
    dx=[1280,600,1010][k]
    lum=np.exp(-((x-dx)**2+(y-500)**2)/390000)
    a=np.array([17,22,39])+lum[:,:,None]*[[176,83,48],[34,100,137],[200,112,56]][k]
    a+=np.exp(-((y-530)/147)**2)[:,:,None]*[42,30,29]
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')).resize((W,H))
    d=ImageDraw.Draw(im)
    for j in range(190):
        u,v=r.randrange(W),r.randrange(500)
        d.ellipse((u,v,u+2,v+2),gold)
    u,v=[(1380,280),(548,245),(1040,280)][k]
    d.ellipse((u-98,v-98,u+98,v+98),cream)
    for layer,col in enumerate(['#514154' if k!=1 else '#29405b','#28283e','#171f34']):
        u=-10
        while u<W:
            w=r.randrange(70,152)
            v=r.randrange(350,510)+layer*103
            d.rectangle((u,v,u+w,820),col)
            d.polygon([(u-4,v),(u+w*.55,v-r.randrange(23,100)),(u+w+5,v)],col)
            d.rectangle((u+14,v-55,u+25,v),col)
            for i in range(u+12,u+w-10,23):
                for j in range(v+18,720,37):
                    if r.random()<.3:d.rectangle((i,j,i+7,j+15),r.choice([gold,'#ac735c','#6296aa']))
            u+=w
    im=im.filter(ImageFilter.GaussianBlur(3))
    d=ImageDraw.Draw(im)
    for u in [221,711,1201,1691]:
        d.rectangle((u,0,u+23,739),dark)
        d.line((u+23,0,u+23,702),'#aa7759',3)
    d.rectangle((0,0,W,135),dark)
    d.rectangle((0,700,W,H),'#352337')
    for j in range(110):
        u,v=r.randrange(W),r.randrange(705,930)
        d.line((u,v,u+r.randrange(45,714),v),'#4b3040',r.randrange(1,4))
    for flip in [False,True]:
        for j in range(15):
            x=145+j*13
            p=[(0,0),(x,0),(x-70,360),(x-165,640),(x-120,895),(0,895)]
            d.polygon([(W-u if flip else u,v) for u,v in p],['#221e32','#181b30','#2c2337'][j%3])
    im=im.filter(ImageFilter.GaussianBlur(1.4))
    d=ImageDraw.Draw(im)
    if k!=2:
        for side in (-1,1):
            for off in range(42,-1,-3):
                def curve(x,v):
                    return (960+side*x,v+off-56*sin(pi*x/625)-.07*x)
                pts=[curve(x,380) for x in range(0,581,10)]+[curve(x,802) for x in range(670,-1,-10)]
                d.polygon(pts,'#841f38' if off>=39 else ('#bf875c' if off%6 else '#e5bd85'))
            for x in range(670):
                h=1-.36*math.exp(-x/54)-.14*(x/670)**2
                d.line([curve(x,380+max(0,(x-580)*4.69)),curve(x,802)],tuple(int(q*h) for q in ([253,224,173] if k==0 else [194,215,212])))
        for u in [594,1315]:
            for y in (386,654):
                d.line((u-192,y,u+192,y),'#916648',2)
                d.polygon([(u-9,y),(u,y-6),(u+9,y),(u,y+6)],'#916648')
        text(d,(594,470),'JANE EYRE',55,'#492f35')
        text(d,(594,539),'C H A R L O T T E   B R O N T Ë',18,'#714838','Sans')
        text(d,(594,603),'XXVII',24,'#714838')
        for j in range(10):
            for u in range(1110,1510,46):
                y=418+22*j
                d.line((u,y,u+r.randrange(19,43),y),'#a98969',3)
    else:
        d.ellipse((565,764,1360,851),'#1c182b')
        for x in (741,1151):
            d.rectangle((x,311,x+28,798),'#512836')
            d.line((x,311,x,798),gold,4)
            d.ellipse((x-6,284,x+34,323),'#99523b')
        for x in range(805,1130,37):
            d.rectangle((x,387,x+13,604),'#5e3134')
            d.line((x,387,x,604),gold,2)
        d.rounded_rectangle((722,328,1196,407),20,'#793736',outline='#e69c60',width=5)
        d.polygon([(735,583),(1181,583),(1232,653),(678,653)],'#a6543e')
        d.rounded_rectangle((677,645,1234,685),10,'#783335',outline='#d67f48',width=3)
        for u in (692,1180):d.rectangle((u,686,u+32,823),'#633138')
        for u in range(788,1145,39):d.ellipse((u,368,u+7,375),gold)
        d.line([(1440,790),(1440,544),(1282,415)],dark,15)
        d.ellipse((1371,766,1516,803),dark)
        d.rounded_rectangle((1217,374,1308,428),21,dark)
        for u in range(1237,1282,8):d.line((u,384,u,416),'#736173',2)
    y,x=np.mgrid[0:H:4,0:W:4]
    mask=np.clip(1-.24*((x-960)/960)**2-.85*np.clip((y-736)/132,0,1),.03,1)
    im=Image.composite(im,Image.new('RGB',im.size,dark),Image.fromarray((255*mask).astype('uint8')).resize(im.size))
    grain=np.random.default_rng(k).normal(128,3,(H,W)).astype('uint8')
    return ImageChops.add(im,Image.fromarray(grain).convert('RGB'),offset=-128)

@lru_cache(2)
def ribbon(back):
    a=Image.new('RGBA',(192,491))
    d=ImageDraw.Draw(a)
    d.polygon([(0,0),(191,0),(191,490),(96,417),(0,490)],'#943541' if back else '#ba3940')
    for x in (9,181):d.line((x,5,x,467),gold,2)
    for j,s in enumerate('同意' if back else '一定'):
        text(d,(96,105+j*99),s,77,cream,'tc')
    text(d,(96,312),'CONSENT' if back else 'MUST',25,gold)
    d.line((32,360,159,360),gold,2)
    d.ellipse((87,23,105,41),dark)
    return a

def frame(k,t):
    scale=1+.075*ease(t/12)
    w,h=W/scale,H/scale
    u=(W-w)*[.72,.6,.5][k]
    im=world(k).resize((W,H),Image.Resampling.BILINEAR,box=(u,(H-h)*.49,u+w,(H-h)*.49+h))
    if k<2:
        angle=pi*ease((t-3.6)/2.6) if k else 0
        x=1300+33*sin(t*.6)-168*sin(angle)
        y=488+10*sin(t*.9)-(590*(1-ease(t/2.8)) if k==0 else 87*sin(angle))
        a=ribbon(angle>pi/2).resize((max(3,int(192*abs(cos(angle)))),491),Image.Resampling.BICUBIC)
        a=a.rotate(-5+5*sin(t*.7),expand=True,resample=Image.Resampling.BICUBIC)
        pos=(int(x-a.width/2),int(y-a.height/2))
        shadow=a.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda x:x*.28)
        im.paste(dark,(pos[0]+15,pos[1]+15,pos[0]+15+a.width,pos[1]+15+a.height),shadow)
        im.paste(a,pos,a)
    d=ImageDraw.Draw(im,'RGBA')
    if k==2:
        x=1710-826*ease(t/7)
        d.polygon([(x,136),(x+108,136),(x-90,824),(x-130,754),(x-200,824)],(250,73,48,75))
    for j in range(64):
        x=270+(j*329.7+13*t)%1380
        y=139+(j*73-t*9)%632
        b=2+sin(j+t)
        d.ellipse((x-b,y-b,x+b,y+b),(255,235,185,int(89+79*sin(j+t))))
    text(d,(960,72),shots[k][1],30,gold,'Sans')
    en,zh=shots[k][4][min(2,int(t/4))]
    text(d,(960,898),en,51)
    text(d,(960,980),zh,39,gold,'tc')
    fade=min(ease(t/.52),ease((12-t)/.52))
    return im if fade==1 else Image.blend(Image.new('RGB',im.size,dark),im,fade)

def render():
    links=check()
    (out/'links.json').write_text(json.dumps(links,ensure_ascii=False,indent=2))
    with wave.open('suite.wav') as f, wave.open(str(out/'motif.wav'),'wb') as dest:
        dest.setparams(f.getparams())
        for n,*_ in shots:
            r=f.getframerate()
            f.setpos((n-1)*60*r)
            a=np.frombuffer(f.readframes(12*r),'<i2').reshape(-1,2).astype(float)
            a[:r//2]*=np.linspace(0,1,r//2)[:,None]
            a[-r:]*=np.linspace(1,0,r)[:,None]
            dest.writeframes(a.astype('<i2').tobytes())
    cmd='ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 24 -i - -i out/motif.wav -c:v libx264 -preset veryfast -threads 5 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart out/Jane-Eyre-2112.mp4'
    with sp.Popen(cmd.split(),stdin=sp.PIPE) as p:
        for k in range(3):
            for i in range(288):p.stdin.write(frame(k,i/24).tobytes())
    if p.returncode:raise SystemExit(p.returncode)

if __name__=='__main__':
    if 'still' in sys.argv:
        check()
        a=Image.new('RGB',(640,1080))
        for k in range(3):a.paste(frame(k,7).resize((640,360)),(0,360*k))
        a.save('out/frames.jpg',quality=92)
    else:render()
