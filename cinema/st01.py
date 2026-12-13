"""Yesterday / ST01. Render from scratch with Pillow, numpy and ffmpeg."""
from math import sin,cos,pi
import random, subprocess, wave, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import numpy as np

W,H=1920,1080
ink='#101831'
gold='#ffc775'
milk='#fff3ce'
def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

@lru_cache(None)
def font(n,face):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+face+'.ttf',n)

def sky():
    y,x=np.mgrid[0:H:3,0:W:3]
    glow=np.exp(-((x-960)**2+(y-850)**2)/490000)
    a=np.array([10,17,43])+glow[:,:,None]*[50,96,114]
    a+=np.exp(-((y-770)/175)**2)[:,:,None]*[113,47,8]
    return Image.fromarray(a.astype('uint8')).resize((W,H),Image.Resampling.BICUBIC)
bg=sky()
r=random.Random(8)
stars=[(r.randrange(W),r.randrange(720),r.random()*6) for _ in range(150)]
def frame(t):
    im=bg.copy()
    d=ImageDraw.Draw(im)
    poly=d.polygon
    line=d.line
    rect=d.rectangle
    def dot(x,y,s,c):
        d.ellipse((x-s,y-s,x+s,y+s),c)
    def label(y,msg,n,c=milk,x=960,f='Serif'):
        d.text((x,y),msg,font=font(n,f),anchor='mm',fill=c)
    def star(x,y,s):
        poly([(x+cos(i*pi/4)*s*(.28 if i%2 else 1),y+sin(i*pi/4)*s*(.28 if i%2 else 1)*1.5) for i in range(8)],milk)
    for x,y,a in stars:
        if a>5.6:star(x,y,5+3*sin(t*2+x))
        else:dot(x,y,1.5+sin(x+t), '#9bbecb')
    def town(speed):
        dot(1750-2*t,161,85,milk)
        for k in range(3):
            rng=random.Random(k)
            x=-150-int(speed*(k+1))
            while x<1930:
                w=rng.randint(65,158)
                y=rng.randint(555,740)+k*125
                c=['#385273','#223455',ink][k]
                rect((x,y,x+w,1080),c)
                poly([(x-5,y),(x+w*.55,y-rng.randint(18,79)),(x+w+5,y)],c)
                rect((x+16,y-49,x+27,y),c)
                for u in range(x+12,x+w-13,24):
                    for v in range(y+20,1080,41):
                        if rng.random()<.32:rect((u,v,u+9,v+17),rng.choice([gold,'#bf8261','#6592a0']))
                x+=w
    def plane(x,y,size,angle,bank):
        def project(u,v,z):
            b=v*cos(bank)-z*sin(bank)
            h=v*sin(bank)+z*cos(bank)
            scale=size/(1+.16*b)
            return x+scale*(u*cos(angle)-h*sin(angle)),y+scale*(u*sin(angle)+h*cos(angle))
        tip=project(1,0,0)
        for side,c in [(-1,'#ffd58d'),(1,'#fff6d8')]:
            fold=project(-.67,.07*side,0)
            poly([tip,project(-.98,.82*side,-.13),fold],c)
            poly([tip,fold,project(-.67,0,.38)],'#b96845' if side<0 else '#e89955')
    if t<6:
        town(t*9)
        label(160,'К И Ї В     /     2 0 2 6',29,gold,f='Sans')
        label(275,'Коли закінчиться війна?',72)
        label(370,'When will the war end?',42)
        plane(-160+t*365,530+66*sin(t*1.4),110,.25*cos(t*1.4),.6+.33*sin(t*2))
    elif t<14:
        # Perspective drawer, moving toward the camera.
        a=ease((t-6.4)/3.6)
        z=1+.065*(t-6)
        def p(x,h,b):
            k=1/(1-b*.00056)
            return (960+(x+.12*b)*k*z,550+(h+.42*b)*k*z)
        def face(coords,c):
            poly([p(*v) for v in coords],c)
        def front(w,h,j,b,c):
            face([(-w,h,b),(w,h,b),(w,j,b),(-w,j,b)],c)
        face([(-590,-142,0),(590,-142,0),(590,-142,-550),(-590,-142,-550)],'#b46849')
        front(590,-142,380,0,'#603346')
        front(612,-148,-118,0,'#e79659')
        front(550,-96,100,0,ink)
        b=360*a
        face([(-510,-85,0),(510,-85,0),(510,-85,b),(-510,-85,b)],gold)
        face([(-482,-85,0),(482,-85,0),(482,-85,b),(-482,-85,b)],milk)
        front(530,-85,75,b,'#8f4840')
        front(512,-72,59,b,'#efac62')
        front(508,-69,56,b,'#a5523e')
        x,y=p(0,-10,b)
        dot(x,y,33*z,'#512d37');dot(x,y-5,24*z,gold)
        for i in range(65):
            q=(t*.36+i*.618)%1
            star(960+sin(i*77+q)*a*(300+300*q),470-q*a*490,8*a*(1-q))
        rise=ease((t-8.4)/3)
        if rise:
            y=510-265*rise
            w=420*rise
            d.rounded_rectangle((960-w,y-118*rise,960+w,y+118*rise),14,milk)
            if rise>.65:
                label(y-41,'Учора.',int(66*rise),ink)
                label(y+47,'Y E S T E R D A Y',int(31*rise),'#994232',f='Sans')
    elif t<20:
        for i in range(34):
            q=(i/34+t*.21)%1
            s=20+1150*q**3
            x=960+sin(t+q*4)*s*.15
            d.ellipse((x-s,540-s*.68,x+s,540+s*.68),outline='#568995',width=1+int(q*3))
        for i,year in enumerate(('2026','2156')):
            x=960+(2*i-1)*(625-350*ease((t-14)/4))
            d.rounded_rectangle((x-202,377,x+202,685),18,milk)
            rect((x-202,397,x+202,457),['#b55542','#216775'][i])
            for j in [-1,1]:dot(x+j*137,412,11,ink)
            label(562,year,103,ink,x)
        rect((0,752,W,1080),ink)
        label(832,'А чиє це «вчора»?',59)
        label(915,'Whose yesterday?',40,gold)
    else:
        town((t-20)*6)
        if t<25:
            label(214,'Напишімо разом, яким буде завтра.',60)
            label(304,'Let’s write tomorrow together.',40,gold)
            for i in range(7):
                u=t-20-i*.28
                plane(520*u-240,705-58*u+69*sin(i*3.5+u),109-i*9,-.14+.14*cos(u+i),.6+.25*sin(i+t))
        else:
            label(154,'В Ч О Р А',39,gold,f='Sans')
            label(307,'Yesterday',156)
            label(462,'The Day Before the War Ended',47)
            line((734,544,1186,544),gold,3)
            rect((0,970,W,H),ink)
            label(1020,'A N   I M A G I N E D   F U T U R E     /     S T   0 1',23,gold,f='Sans')
    alpha=min(ease(t/.6),ease((30-t)/1.1))
    for cut in (6,14,20,25):
        alpha=min(alpha,.18+.82*ease(abs(t-cut)/.27))
    if alpha<1:im=Image.blend(Image.new('RGB',im.size,ink),im,alpha)
    return im

def music():
    rate=48000
    mix=np.zeros(30*rate)
    def key(start,n,vol):
        pos=int(start*rate)
        x=np.arange(min(rate*4,len(mix)-pos))/rate
        a=2*pi*440*2**((n-69)/12)*x
        tone=np.sin(a)+.32*np.sin(2.002*a)+.14*np.sin(3.01*a)*np.exp(-x*3)
        mix[pos:pos+len(x)]+=vol*tone*np.minimum(x*70,1)*np.exp(-1.45*x)
    for i,(root,melody) in enumerate([(50,[69,73,76]),(47,[74,69,66]),(43,[71,74,78]),(45,[76,73,69]),(47,[66,69,74]),(43,[71,78,81]),(50,[76,74,69]),(45,[73,76,81]),(43,[83,81,78]),(50,[76,73,74])]):
        key(3*i,root,.19)
        key(3*i+.42,root+7,.12)
        for j,n in enumerate(melody): key(i*3+j*.77+.15,n,.18)
    mix[-rate:]*=np.linspace(1,0,rate)
    with wave.open('score.wav','wb') as f:
        f.setparams((1,2,rate,0,'NONE',''))
        f.writeframes((mix*28000).astype('<i2').tobytes())

if __name__=='__main__':
    if 'preview' in sys.argv:
        sheet=Image.new('RGB',(960,810))
        for i,t in enumerate([2.8,8,12,18,22.8,27]):
            sheet.paste(frame(t).resize((480,270)),(480*(i%2),270*(i//2)))
        sheet.save('preview.jpg',quality=92)
    else:
        music()
        with subprocess.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 24 -i - -i score.wav -c:v libx264 -threads 6 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -movflags +faststart Yesterday.mp4'.split(),stdin=subprocess.PIPE) as proc:
            for i in range(720):proc.stdin.write(frame(i/24).tobytes())
        if proc.returncode:raise SystemExit(proc.returncode)
