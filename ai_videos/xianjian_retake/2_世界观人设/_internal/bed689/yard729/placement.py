from pathlib import Path
import json,math
d=Path(__file__).resolve().parent
g={}
for s in ['yuhang','yuhang_after']:
    obj=json.loads((d/(s+'.json')).read_text('utf8'))['objects']
    g[s]=[(k,a,b)for k,(a,b,t,h,ty,p)in obj.items()if not h and ty in ['MESH','CURVE'] and b[2]>.1 and a[2]<1.77 and b[0]>4.1 and a[0]<11 and a[1]<-17 and b[1]>-23 and k not in ['砖隙春草','巷边草和井缝草','垂柳']]
def hits(x,y,r=.32,h=1.77):
    return sorted(set(k for groups in g.values()for k,a,b in groups if a[0]<x+r and b[0]>x-r and a[1]<y+r and b[1]>y-r and a[2]<h))
tests=[]
for x0 in [7.52,7.25,7.1,6.99]:
    for y0 in [-20.731,-21,-21.1,-20.5]:
        left=(x0-1.4,y0-.90);right=(x0+1.4,y0+.90)
        objs=[(x0,y0,.98,1.24),(*left,.45,.60),(*right,.45,.60),(x0-1.65,y0+.67,.27,.5)]
        if any(hits(*z) for z in objs):continue
        best=[]
        for pt,sign in [(left,-1),(right,1)]:
            for ang in [0,15,30,45,60,75,90,-15,-30,-45,-60,-75,-90]:
                x=pt[0]+sign*.86*math.cos(math.radians(ang));y=pt[1]+sign*.86*math.sin(math.radians(ang))
                if x<4.89 or hits(x,y,.36):continue
                if any(math.hypot(x-a,y-b)<r+.39 for a,b,r,h in objs):continue
                best.append([round(x,3),round(y,3)]);break
        if len(best)==2:tests.append(dict(objects=objs,people=best))
print(len(tests),tests[:1])
(d/'placement.json').write_text(json.dumps(dict(excluded=['砖隙春草','巷边草和井缝草','垂柳'],cases=tests),indent=1,ensure_ascii=False),'utf8')
