"""PAL98 → 片场坐标。所有坐标以米为单位，+X 向游戏右下，+Y 向右上，+Z 向上。"""
import os,sys,math,json,bisect
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
DRAMA=HERE.parents[2]
REPO=DRAMA.parents[1]
WORK=HERE/'_build'
PBR=DRAMA/'2_世界观人设/background/_internal/hill_temple/_build/pbr'
TITLES={'hill':'十里坡山径','temple':'山神庙外坪','shrine_hall':'山神庙正殿'}
NODES={'hill':'hill','temple':'temple.court','shrine_hall':'temple.hall'}
SITES={'hill':'hill','temple':'temple','shrine_hall':'temple'}
ANG={'front':'正向','reverse':'反向','side':'侧向','wide':'广角空间总览','plan':'俯视布局'}
def load_grid(key):return json.loads((HERE/'game/sweep'/key/'grid.json').read_bytes())
def load(p):return json.loads(Path(p).read_bytes())
def dump(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    q=p.with_suffix(p.suffix+'.new')
    q.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8');q.replace(p)
def clip(x,a=0,b=1):return min(max(a,x),b)
def smooth(x):
    q=clip(x)
    return q*q*(3-2*q)
def interp(i,table):
    j=clip(bisect.bisect_right(table,(i,float('inf'))),1,len(table)-1)
    (a,b),(c,d)=table[j-1:j+1]
    return b+(d-b)*(i-a)/(c-a)
# 外壁与门外灰方石台。E/W占12格，N/S占6格。沿四墙外侧0.5格落在柱外。
TX=[(46,-23.7),(58.4,-13.95),(69,-7.08),(70.5,-5.68),(75.5,-.94),(77.5,.94),(82.5,5.68),(91,13.2),(104.5,24),(140,52.4)]
TY=[(-20,31),(4,13.01),(5.5,11.54),(11.5,0),(13.5,-1.70),(29,-14.1),(89,-62.1)]
# 屋内以可走格和陈设实际轮廓为依据，在半步门槛收拢至1.88 m。柱线X±5.51，内壁Y 0.10…11.34。
RX=[(37.5,-5.35),(41,-3.3),(45,-.60),(46,0),(47,.60),(55.5,5.35)]
RY=[(-4.5,11.25),(-2.5,10.24),(-.5,9.15),(2,7.95),(8.5,4.93),(11.5,3.46),(17,1.19),(18,.59),(18.5,0)]
def xy(key,u,v):
    if key=='hill':return ((u-96)*.78,(32-v)*.78)
    if key=='temple':return interp(u,TX),interp(v,TY)
    if key=='shrine_hall':
        x=interp(u,RX)
        # 增加倒匾与两盏残灯的错位，格点仍在同一侧
        return x,interp(v,RY)
    raise KeyError(key)
def uv(key,x,y):
    if key=='hill':return x/.78+96,32-y/.78
    ax,ay=(TX,TY) if key=='temple' else (RX,RY)
    return interp(x,[(b,a) for a,b in ax]),interp(y,[(b,a) for a,b in ay[::-1]])
# 坡脚与镇西过渡，区外站位为交接面假设，不修改镇区。
H_GATE=xy('hill',17.5,4.5)
T_GATE=xy('temple',104.5,12.5)
TOWN=xy('hill',176.5,64)
HERO=xy('hill',151.1,60.45)
OLD_OAK=(155.33,64.895)
# 脚下道路的连续坡度。入口平接，其余按路径自然抬升。
def grade(x,y):
    d=(TOWN[0]-x)*.094+(y-TOWN[1])*.052
    return d+.24*math.sin(.18*x-.12*y)+.19*math.cos(.21*y+.13*x)
def floor_t(x,y):
    # 寺前48米内缓坡，南路从(64,25)经(64,43)向下；继续进入下层盘道。
    rim=smooth((-y-5)/29)
    lower=-.184-rim*2.63-smooth((-y-25)/45)*2.4-.85*smooth((x-4)/32)*rim
    return lower+(.076*math.sin(x*.36+y*.12)+.054*math.sin(y*.39-x*.16)+.013*y)*smooth(max(abs(x)-6.2,y-12.4,-y-2)/8)
H_ROUTE=[(177,64),(169,63),(164,62),(157,60.95),(151,60.42),(146,60.96),(142,63),(140,67),(137,73),(135,80)]
H_HIGH=[(158,61.1),(155,59.93),(152.4,57.29),(150,54.08),(149.65,51),(149,48),(149.7,44),(148,41),(146,37),(141,35),(137,30)]
T_ROUTE=[(105,12.5),(102,12.7),(96,13.3),(90,14),(87,15.2),(80,16),(74,16.4),(70,16.1),(66,15.5),(62,14.55),(60,13.6),(58,11.5),(58,9.8)]
# 原图树与孤石在非通行格。南缘另有枯枝。
PINES=[(52,-11),(55,-13),(55,-4),(57,-9),(53,3),(63,3),(68,-4),(72,-8),(85,-1),(94,9),(96,-1),(74,25),(86,22),(61,32),(110,33),(122,35)]
CULTIVARS={'龙涎草':(93,-22),'止血草':(64,48)}
def stone_apron():
    # 原机东南角 (84,13)、西南角 (69,13)，再走一步回到草地。背面按东端及屋身同宽外推。
    left,north=xy('temple',68.5,3.5)
    right,south=xy('temple',84.5,13.5)
    return left,right,south,north
def insidewalk(key,x,y):
    if key!='temple':return False
    from edition import version
    if int(version(key)[1:])<9:return abs(x)<=6.38 and -.91<=y<=12.14
    west,east,south,north=stone_apron()
    return west<=x<=east and south<=y<=north
def at(key,x,y):
    if key=='shrine_hall' or insidewalk(key,x,y):return 0.
    return surface(key).sample(x,y)
def loc(key,u,v,z=0):
    x,y=xy(key,u,v)
    return x,y,at(key,x,y)+z
class Terrain:
    def __init__(self,key):
        self.key=key
        z=np.load(WORK/(f'{key}_joined.npz' if os.environ.get('HILL_JOINED','1')=='1' and (WORK/f'{key}_joined.npz').exists() else f'{key}.npz'))
        self.x0,self.y0,self.step=map(float,z['meta'])
        self.h,self.w,self.d=z['elev'],z['walk'],z['edge']
        self.shape=self.h.shape
        self.kind=z['kind'] if 'kind' in z else None
    def owner(self,x,y):
        u=int((x-self.x0)/self.step);v=int((y-self.y0)/self.step)
        return self.kind is None or (0<=u<self.kind.shape[1] and 0<=v<self.kind.shape[0] and self.kind[v,u]==1)
    def sample(self,x,y,layer='h'):
        u=clip((x-self.x0)/self.step,0,self.shape[1]-1.000001);v=clip((y-self.y0)/self.step,0,self.shape[0]-1.000001)
        i=int(u);j=int(v);a=u-i;b=v-j
        buf=getattr(self,layer)
        return ((1-a)*(1-b)*float(buf[j,i])+a*(1-b)*float(buf[j,i+1])+(1-a)*b*float(buf[j+1,i])+a*b*float(buf[j+1,i+1]))
_cached={}
def surface(key):
    if key not in _cached:_cached[key]=Terrain(key)
    return _cached[key]
def stage_offset():
    return H_GATE[0]-T_GATE[0],H_GATE[1]-T_GATE[1],at('hill',*H_GATE)-at('temple',*T_GATE)
def space_data():
    result={}
    for key in TITLES:
        d=load_grid(key)
        seen=[loc(key,*p)for p in d['seen']]
        n=np.array(seen)
        result[key]=dict(count=len(seen),min=n.min(0).tolist(),max=n.max(0).tolist(),area=NODES[key])
    result['tGate']=loc('temple',104.5,12.5);result['hGate']=loc('hill',17.5,4.5)
    result['town']=loc('hill',176.5,64);result['templeOffset']=stage_offset()
    return result
