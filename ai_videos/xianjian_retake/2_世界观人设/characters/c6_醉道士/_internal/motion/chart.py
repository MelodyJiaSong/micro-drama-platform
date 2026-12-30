"""将 Unity 输出的坐标直接绘制为分析图。无底图，不修改游戏与摄影原片。"""
from pathlib import Path
import csv, math
from PIL import Image, ImageDraw, ImageFont
from itertools import groupby

M=Path(__file__).resolve().parent
paper='#f9f6ed'
ink='#1b343a'
gold='#ac652e'
jade='#126d65'
blu='#3667a6'
lav='#955781'
soft='#e0e2d8'
faint='#7d8d8b'
def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if bold else 'msyh.ttc'),size)
def parse(file):
    with file.open(encoding='utf-8-sig') as fh:
        return [{k:float(v) for k,v in r.items() if v} for r in csv.DictReader(fh)]
def plot(take,caption,peak,dest):
    pose=parse(take/'pose.csv')
    blades=parse(take/'swords.csv')
    n=len(pose)
    h=Image.new('RGB',(1920,1080),paper)
    d=ImageDraw.Draw(h)
    def label(x,y,txt,size=23,tone=ink,bold=False,anchor='la'):
        d.text((x,y),str(txt),font=font(size,bold),fill=tone,anchor=anchor)
    def dot(p,color,r):
        x,y=p;d.ellipse((x-r,y-r,x+r,y+r),fill=color)
    def arrow(p,q,color,w=4):
        if math.dist(p,q)<2:return
        d.line([p,q],fill=color,width=w)
        a=math.atan2(q[1]-p[1],q[0]-p[0])
        d.polygon([q]+[(q[0]+14*math.cos(a+u),q[1]+14*math.sin(a+u)) for u in (2.61,-2.61)],fill=color)
    label(63,46,'c6     /     '+caption,40,ink,True)
    label(1855,53,f'{take.name}     ·     {take.parent.name}      /      U000 – U{n-1:03d}     /     30 fps',24,jade,True,'ra')
    d.line((63,122,1857,122),fill=ink,width=3)
    parts=[('hip','骨盆',ink),('rPalm','演员右掌',gold),('lPalm','演员左掌',jade),('focus','特写跟踪点',faint)]
    if blades:parts.append(('tip','剑尖',blu))
    for i,(_,tag,col) in enumerate(parts):
        dot((117+285*i,170),col,10)
        label(146+285*i,150,tag,25,col,True)
    label(1855,154,'线随时间向箭头推进     ○  峰值',21,ink,False,'ra')
    label(65,243,'01    俯视走位',28,ink,True);label(876,247,'横轴 X    纵轴 Z    /    m',21,faint,False,'ra')
    label(1008,243,'02    立面轨迹',28,ink,True);label(1826,247,'横轴 X    纵轴 Y    /    m',21,faint,False,'ra')
    # Segments are split when the object is hidden or the number of blades changes.
    runs=[]
    for key,tag,col in parts:
        if key=='tip':
            for i in sorted({int(p['blade']) for p in blades}):
                sub=[p for p in blades if int(p['blade'])==i]
                runs.append((key,col,sub))
        else:runs.append((key,col,[p for p in pose if p['visible'] or key=='focus']))
    def proj(cx,vertical):
        axes=['X',vertical]
        rng=[[p[k+axis] for k,c,rows in runs for p in rows if k!='focus' and k+axis in p] for axis in axes]
        if not all(rng):return
        center=[(max(s)+min(s))*.5 for s in rng]
        zoom=min(755/max(1.5,max(rng[0])-min(rng[0])+.42),420/max(1.5,max(rng[1])-min(rng[1])+.42))
        center[1]=max(0.0,center[1]) if vertical=='Y' else center[1]
        def pix(x,y):return (cx+(x-center[0])*zoom,523-(y-center[1])*zoom)
        def visible(pt):return cx-373<pt[0]<cx+373 and 308<pt[1]<739
        for i in [0,1]:
            spacing=.25 if zoom>=245 else (.5 if zoom>=119 else (1 if zoom>=60 else 2))
            for k in range(-100,101):
                v=k*spacing
                if i==0:
                    x=pix(v,0)[0]
                    if cx-368<x<cx+370:
                        d.line((x,302,x,744),fill=soft if k else faint,width=1 if k else 2)
                        label(x,751,f'{v:g}',17,faint,False,'ma')
                else:
                    y=pix(0,v)[1]
                    if 305<y<741:
                        d.line((cx-376,y,cx+376,y),fill=soft if k else faint,width=1 if k else 2)
                        label(cx-393,y,f'{v:g}',17,faint,False,'rm')
        for k,col,rows in runs:
            prev=None;arm=None;length=0
            for r in rows:
                if not k+'X' in r:continue
                pt=pix(r[k+'X'],r[k+vertical])
                f=int(r['frame'])
                if visible(pt):
                    if prev and f==prev[0]+1 and math.dist(pt,prev[1])<110 and (k!='tip' or (pose[f]['blades']==pose[f-1]['blades'] or pose[f]['blades']>pose[f-1]['blades']>1)):
                        d.line((prev[1],pt),fill=col,width=2 if k in ('tip','focus') else 4)
                        length+=math.dist(pt,prev[1])
                        if arm and length>113 and math.dist(pt,arm)>14:
                            arrow(arm,pt,col,3);length=0;arm=None
                    if arm is None or math.dist(pt,arm)>25:arm=pt
                    prev=f,pt
                    if f==peak:
                        x,y=pt
                        d.ellipse((x-7,y-7,x+7,y+7),fill=paper,outline=col,width=4)
                else:prev=arm=None
    proj(505,'Z');proj(1454,'Y')
    d.line((62,814,1854,814),fill=soft,width=2)
    label(64,841,'03    时标',25,ink,True)
    label(64,888,'髋高  /  m',19,ink)
    label(64,934,'剑数  /  把',19,blu)
    label(64,988,'U  /  帧',19,faint)
    line=lambda f:240+1590*f/(n-1)
    maxb=max(1,max(r['blades'] for r in pose))
    for idx,key,col,y0,div in [(0,'hipY',ink,922,max(.3,max(r['hipY'] for r in pose))),(1,'blades',blu,973,maxb)]:
        d.line((240,y0,1830,y0),fill=soft,width=2)
        for vis,sub in groupby(pose,key=lambda r: r['visible'] or idx):
            pts=[(line(r['frame']),y0-39*r[key]/div) for r in sub]
            if vis and len(pts)>1:d.line(pts,fill=col,width=4)
        label(1850,y0-28,f'{div:.1f}' if not idx else str(int(maxb)),17,col)
    for f in [*range(0,n-1,30*max(1,round(n/360))),n-1]:
        if f!=n-1 and line(n-1)-line(f)<55:continue
        label(line(f),987,str(f),18,faint,False,'ma')
    x=line(peak);d.line((x,879,x,980),fill=gold,width=3)
    label(x,843,'U'+str(peak),21,gold,True,'ma')
    label(1854,1033,'世界坐标投影    ·    轨迹略去画外点与切换    ·    同一序号不等于同一把实体剑',18,faint,False,'ra')
    h.save(dest)
if __name__=='__main__':
    import sys,json
    take=M/'takes'/sys.argv[1]/sys.argv[2]
    plot(take,sys.argv[3],json.loads((take/'quality.json').read_text())['peak'],take/'analysis.png')
