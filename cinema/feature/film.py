"""Render one ten-minute chapter. Run in this directory."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import sin,cos,pi
from functools import lru_cache
import subprocess,sys,random
from pathlib import Path
W,H=1280,720
paper='#ffefc8'
navy='#101831'
gold='#ffbc68'
acts=['黃線','昨天','第一頁','空位','斷音','鉛筆','兩種筆跡','星期六','還書日']
rows=[l.split('|') for l in Path('story.txt').read_text().splitlines()]
@lru_cache(None)
def font(n):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',n,index=3)
def page(i):
    r=random.Random(i)
    act=i//10
    y,x=np.mgrid[:H:4,:W:4]
    hue=[[44,100,132],[74,72,143],[43,121,121],[67,82,121],[45,48,91],[121,72,89],[38,110,135],[148,88,62],[52,122,139]][act]
    a=np.array([12,19,43])+np.exp(-((x-610)**2+(y-430)**2)/305000)[:,:,None]*hue
    im=Image.fromarray(a.astype('uint8')).resize((W,H))
    d=ImageDraw.Draw(im)
    def dot(x,y,r,c): d.ellipse((x-r,y-r,x+r,y+r),c)
    def box(x,y,w,h,c): d.rectangle((x,y,x+w,y+h),c)
    def txt(x,y,s,n,c=paper):d.text((x,y),s,font=font(n),fill=c,anchor='mm')
    def poly(p,c):d.polygon(p,c)
    def line(p,c,w=3):d.line(p,c,w)
    for _ in range(130):dot(r.randrange(W),r.randrange(400),r.choice([1,1,2]),'#a6c2d6')
    dot(1080-24*(i%10),130,48,paper)
    for k,c in enumerate(['#334667','#202e50',navy]):
        x=-20
        while x<W:
            w=r.randint(54,115)
            h=r.randint(270,352)+k*59
            box(x,h,w,250,c)
            poly([(x,h),(x+w*.47,h-r.randint(8,45)),(x+w,h)],c)
            for u in range(x+9,x+w-10,20):
                for v in range(h+12,478,25):
                    if r.random()<.31:box(u,v,6,10,r.choice([gold,'#7398a8']))
            x+=w
    box(0,465,W,255,navy)
    line([(90,465),(1190,465)],'#b0865e',1)
    txt(171,56,'第 %02d 章   /   '%(act+1)+acts[act],21,gold)
    txt(1135,56,'%02d   /   90'%(i+1),20)
    txt(640,72,rows[i][0],38)
    dot(640,285,151,'#213556')
    d.ellipse((489,134,791,436),outline=gold,width=2)
    c='#af5842'
    # Central emblems recur as objects change hands.
    icon=icons[i]
    if icon=='C':
        for x in [572,690]:box(x,297,12,88,gold)
        box(560,286,155,17,c)
        for x in [568,695]:box(x,185,11,105,c)
        for y in [201,233]:box(568,y,138,16,gold)
        line([(696,218),(723,247),(688,258),(710,207),(731,229)],paper,4)
    elif icon=='B':
        for side in [-1,1]:
            def p(x,y):return (640+x*side,y)
            poly([p(0,226),p(37,208),p(111,206),p(111,339),p(36,343),p(0,361)],gold)
            poly([p(0,222),p(40,199),p(104,196),p(104,328),p(40,328),p(0,352)],paper)
            for y in range(232,316,19):line([p(15,y+8),p(40,y),p(r.randint(64,94),y)],'#97816c',2)
        line([(640,222),(640,352)],c,2)
    elif icon=='K':
        for x in [583,696]:poly([(x-26,255),(x-32,184),(x+31,237)],gold)
        dot(640,279,90,gold)
        for x in (602,678):
            dot(x,274,31,paper);dot(x,274,27,navy);dot(x+6,270,6,paper)
        line([(630,274),(650,274)],navy,4)
        poly([(630,308),(650,308),(640,317)],c)
        for s in [-1,1]:
            for dy in [-9,7,23]:line([(640+s*58,315),(640+s*115,315+dy)],paper,2)
    elif icon=='D':
        box(525,231,230,97,c);box(538,241,204,79,navy)
        poly([(538,244),(742,244),(760,296),(520,296)],paper)
        box(520,296,240,51,c);box(524,300,232,43,gold);dot(640,321,11,navy)
        for x,y in [(585,205),(640,182),(697,220)]:txt(x,y,'♪',32,gold)
    elif icon=='A':
        box(544,206,192,156,paper);box(544,206,192,40,c)
        for x in (574,706):box(x,190,9,34,gold)
        txt(640,296,'2112' if i%2==0 else '2026',56,navy)
    elif icon=='T':
        d.rounded_rectangle((520,220,760,334),18,gold)
        for x in range(536,748,43):box(x,235,34,47,navy)
        for x in [564,717]:dot(x,330,23,navy);dot(x,330,12,paper)
        box(737,303,20,10,paper)
    elif icon=='W':
        box(558,185,164,195,gold);box(566,193,148,179,'#477898')
        dot(673,242,24,paper)
        for x in range(566,705,27):box(x,r.randint(271,341),27,31,navy)
        box(636,185,8,195,gold);box(558,280,164,8,gold)
    elif icon=='M':
        box(526,218,228,139,paper)
        line([(526,357),(640,267),(754,357)],c,3)
        poly([(526,218),(640,305),(754,218)],gold)
        dot(640,301,18,c)
    else:
        dot(640,285,103,paper);dot(640,285,85,navy)
        for j in range(12):
            a=j*pi/6
            dot(640+94*sin(a),285+94*cos(a),4,c)
        a=i*pi/6
        line([(640,217),(640,285),(640+56*sin(a),285-56*cos(a))],gold,5)
    if i in (38,67):
        box(650,189,43,158,c)
        poly([(650,347),(671,324),(693,347)],paper)
        for j,ch in enumerate('一定' if i==38 else '同意'):
            txt(671,231+j*43,ch,26)
        txt(592,276,'簡愛',23,navy)
    return im

icons='TCCMDMDMKM'+'BMBWAAMCCB'+'BWDABWWWBB'+'TTTMBTMCBK'+'DODWMKDBWT'+'MWBAKMCTOB'+'BBCMWTKBMW'+'ADWTMCCMWW'+'BAWOOTCDBM'
def render(ch):
    name=f'part{ch+1:02}.mp4'
    cmd=f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 4 -i - -ss {ch*600} -t 600 -i suite.m4a -vf fps=24 -c:v libx264 -preset veryfast -threads 4 -crf 21 -g 240 -pix_fmt yuv420p -c:a aac -b:a 96k {name}'
    with subprocess.Popen(cmd.split(),stdin=subprocess.PIPE) as proc:
        for i in range(ch*10,ch*10+10):
            base=page(i)
            for j,text in enumerate(rows[i][1:]):
                n=34
                while font(n).getlength(text)>1140:n-=1
                ImageDraw.Draw(base).text((640,520+j*69),text,font=font(n),fill=paper,anchor='mm')
                if j==2:base.save(f'page{i+1:02}.jpg',quality=90)
                for k in range(80):
                    a=base.copy()
                    d=ImageDraw.Draw(a)
                    t=j*80+k
                    x=30+1220*t/240
                    y=180+55*sin(t*.054+i)
                    d.polygon([(x+24,y-8),(x-17,y),(x-6,y+5),(x-8,y+15)],fill=paper)
                    d.polygon([(x+24,y-8),(x-8,y+15),(x+2,y+8)],fill=gold)
                    d.line((90,465,90+1100*t/240,465),fill=gold,width=3)
                    proc.stdin.write(a.tobytes())
    if proc.returncode:raise SystemExit(proc.returncode)
if __name__=='__main__':render(int(sys.argv[1])-1)
