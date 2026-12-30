"""按实走的拓扑做连续地形。每格只决定通路；高度、植物与侵蚀带全部是本版设计。"""
from spatial import *
if __name__=='__main__':os.environ['HILL_JOINED']='0'
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
def smoothstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def pathdist(x,y,points):
    ans=1.e7
    for (x0,y0),(x1,y1) in zip(points,points[1:]):
        dx=x1-x0;dy=y1-y0
        t=np.clip(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy),0,1)
        ans=np.minimum(ans,np.hypot(x-x0-dx*t,y-y0-dy*t))
    return ans
def construct(key):
    z=load_grid(key)
    coords=np.array([xy(key,*p)for p in z['seen']])
    step=.236 if key=='hill' else .196
    x0,y0=coords.min(axis=0)-10
    x1,y1=coords.max(axis=0)+10
    x,y=np.meshgrid(np.arange(x0,x1,step),np.arange(y0,y1,step))
    rand=np.random.default_rng(681221)
    def noise(scale):
        a=nd.gaussian_filter(rand.standard_normal(x.shape),scale/step)
        return a/a.std()
    # 每个采样点逆投影回游戏格。碰撞尚需由工程实测。
    u=np.rint([uv(key,a,0)[0]for a in x[0]]).astype(int)
    v=np.rint([uv(key,0,b)[1]for b in y[:,0]]).astype(int)
    mask=np.zeros((300,300),bool)
    for a,b in z['seen']:mask[b+100,a]=1
    occupied=mask[v[:,None]+100,u[None,:]]
    if key=='temple':
        occupied|=((x>-5.9)&(x<5.9)&(y>-.1)&(y<12)) | ((x>23.3)&(x<28.5)&(y>-2.63)&(y<.57))
    else:
        occupied|=((x<-60)&(abs(y-H_GATE[1])<1.68))|((x>62)&(abs(y-TOWN[1])<1.78))
    holes=nd.binary_fill_holes(occupied)&~occupied
    lab,n=nd.label(holes)
    count=np.bincount(lab.ravel())
    little=(count[lab]*step**2<6)&holes
    flat=occupied|little
    outer=nd.distance_transform_edt(~flat)*step
    inner=nd.distance_transform_edt(flat)*step
    edge=nd.gaussian_filter(outer-inner,.33/step)
    nearest=cKDTree(coords).query(np.stack([x,y],-1))[0]
    weather,crag,scree,fine=noise(2.12),noise(.88),noise(.27),noise(.06)
    # 路肩不在格内抬高，以原游戏移动为最低保留范围。自适应高低和斑驳边界。
    bank=smoothstep(.02,1.05,edge)*smoothstep(.52,.88,nearest)
    spur=np.where(holes&(count[lab]*step**2>6),1.,0.)
    if key=='hill':
        base=(TOWN[0]-x)*.094+(y-TOWN[1])*.052+.24*np.sin(.18*x-.12*y)+.19*np.cos(.21*y+.13*x)
        north=smoothstep(-.3,.85, .18+np.sin(x*.07)*.35+(y-4)*.072)
        wall=nd.gaussian_filter(np.maximum(spur,north),1.6/step)
        # 峡壁外沿向右上凸起。下岔谷向南开敞。左支在谷边折回。
        hx,hy=xy('hill',157,56)
        wall=np.maximum(wall,smoothstep(-.3,1.0,y-hy)*smoothstep(-1,2,x-hx+1))
        wall=np.maximum(wall,smoothstep(.6,2.5,inner+spur*6)*spur)
        lowx,lowy=xy('hill',142,51)
        outcrop=np.exp(-((x-lowx)**2+(y-lowy)**2)/42)
        crest=(3.3+weather*.20+crag*.24)*smoothstep(0,1.8,edge)+3.0*smoothstep(1.5,6,edge)
        crest=crest*(1-outcrop*.35)
        down=-3.7*smoothstep(.04,1.47,edge)-7*smoothstep(1,8,edge)
        height=(wall*crest+(1-wall)*down)
        # 压低向谷一侧的侧脊，把原图高草一侧留给低矮片岩。
        height*=1-.57*np.exp(-((x-lowx+4)**2+(y-lowy-.76)**2)/34)
        # 接近岔路的南缘与只见岩侧面的背坡，低处向雾谷跌落，上方留在行走层。
        gap=(1-smoothstep(29,33,x))*smoothstep(16,22,x)*(1-smoothstep(-15.7,-11.3,y))
        height=(1-gap)*height+gap*(down*.644)
        height*=1-.628*np.exp(-((x-12.44)**2+(y+9.12)**2)/82)
        height*=1-.418*np.exp(-((x-27.09)**2+(y+16.49)**2)/94)
        base+=.317*np.exp(-((x-lowx-1.6)**2+(y-lowy+1.6)**2)/17.55)
        # 以有方向性的土色带连接岔口，不将路宽等同整块可行草地。
        a=pathdist(x,y,[xy(key,*q) for q in H_ROUTE])
        b=pathdist(x,y,[xy(key,*q) for q in H_HIGH])
        imprint=1-smoothstep(.46,1.595,np.minimum(a,b)+scree*.12+crag*.18)
        area=np.maximum(smoothstep(31,35,x)*smoothstep(-7,-13,y),smoothstep(32,38,x)*smoothstep(-12,-20,y))
        # 其它岔路取距离场脊线，保留边草与乱石
        midline=(nd.maximum_filter(inner,9)-inner)<.27
        core=nd.distance_transform_edt(~(midline&(inner>.45)))*step
        rural=(1-smoothstep(.4,1.40,core+crag*.13+scree*.1))*smoothstep(.14,.86,inner)
        walk=np.maximum(rural*(1-area),imprint*area)
        walk=np.maximum(walk,smoothstep(-55,-59,x)*(1-smoothstep(.56,1.69,abs(y-H_GATE[1]))))
        walk=np.maximum(walk,smoothstep(58,62,x)*(1-smoothstep(.56,1.69,abs(y-TOWN[1]))))
        wall2=np.exp(-((x-hx-1)**2+(y-hy-1)**2)/24)
        height+=wall2*1.6
    else:
        dist=np.maximum(np.maximum(abs(x)-6.2,y-12.4),-y-2)
        rim=smoothstep(-5,-34,y)
        base=-.184-rim*2.63-smoothstep(-25,-70,y)*2.4-.85*smoothstep(4,36,x)*rim
        base+=(.076*np.sin(x*.36+y*.12)+.054*np.sin(y*.39-x*.16)+.013*y)*smoothstep(0,8,dist)
        # 上方山坳向西南敞开；低处回廊从井外向南折返。背坡独立，不垫高主院。
        high=smoothstep(12,17,y+.49*x)*smoothstep(-7,1,y)
        high=np.maximum(spur*smoothstep(-20,-31,y),high)
        high=nd.gaussian_filter(high,.66/step)
        height=high*(4.1*smoothstep(0,2.35,edge)+3.5*smoothstep(2,7,edge))-(1-high)*(3.82*smoothstep(0,1.38,edge)+7*smoothstep(1.3,8,edge))
        height*=1-.36*np.exp(-((x+15.21)**2+(y-14.02)**2)/81)
        d=pathdist(x,y,[xy(key,*q) for q in T_ROUTE])
        road=1-smoothstep(.44,1.39,d+.085*crag+.09*scree)
        foot=1-smoothstep(.41,1.24,pathdist(x,y,[(0,0),(-.28,-2),(-.03,-3.96)])+.13*crag+.093*scree)
        path=pathdist(x,y,[xy(key,*q)for q in [(63,15),(63,23),(64,33),(64,44),(84,44),(89,44),(93,49),(99,55),(105,60),(108,63),(115,64),(123,65),(133,66)]])
        walk=np.maximum(foot,np.maximum(road,.59*(1-smoothstep(.44,1.28,path+crag*.23+scree*.08))))
        walk=np.maximum(walk,smoothstep(21,24,x)*(1-smoothstep(.5,1.55,abs(y-T_GATE[1])))*smoothstep(-6,-4,y))
    walk=np.clip(walk*(1-smoothstep(-.15,.22,edge)),0,1)
    elev=base+bank*(height+.30*crag+.20*scree+.078*fine)+(.025*crag+.018*scree+.009*fine)*(1-.61*walk)
    # 交接带最后1.5米按同一条水平截面搭接
    if key=='hill':
        bevel=smoothstep(-59,-61,x)*(1-smoothstep(1.2,2.2,abs(y-H_GATE[1])))
        elev=elev*(1-bevel)+grade(*H_GATE)*bevel
    else:
        bevel=smoothstep(22,23.95,x)*(1-smoothstep(1.2,2.2,abs(y-T_GATE[1])))
        elev=elev*(1-bevel)+floor_t(*T_GATE)*bevel
        # 一层台基下土体上沿，避免穿过红砖
        elev=base+(elev-base)*(.36+.64*smoothstep(.55,1.23,nearest))
        elev=base+(elev-base)*np.where(bevel>.98,0,1)+bevel*(floor_t(*T_GATE)-base)*np.where(bevel>.98,1,0)
        apron=smoothstep(0,1.75,np.maximum(np.maximum(abs(x)-6.65,-1.31-y),y-12.65))
        elev=elev*apron-.178*(1-apron)
        elev=nd.gaussian_filter(elev,.064/step)
    # 暴露端以外向纵深跌落，远山另建
    outside=np.minimum(np.minimum(x-x0,x1-x),np.minimum(y-y0,y1-y))
    elev-=12*smoothstep(5,.15,outside)
    np.savez_compressed(WORK/f'{key}.npz',meta=[x0,y0,step],elev=elev.astype('f'),walk=walk.astype('f'),edge=edge.astype('f'))
    # 审阅用剖面与全图
    dx,dy=np.gradient(elev,step)
    relief=1.15*np.clip(.84*(1+.38*dx-.4*dy)/np.sqrt(1+dx*dx+dy*dy),.22,1.28)
    rgb=(np.array([60,85,42])[None,None,:]+np.array([108,57,59])[None,None,:]*walk[:,:,None]+24*bank[:,:,None])*relief[:,:,None]
    im=Image.fromarray(np.uint8(np.clip(rgb[::-1],0,255)))
    dr=ImageDraw.Draw(im)
    for a,b in coords:
        i=int((a-x0)/step);j=im.height-1-int((b-y0)/step);dr.point((i,j),'#d6d2ad')
    im.save(HERE/'game/maps'/f'{key}_topology.png')
    print(key,x.shape, 'height', np.amin(elev),np.amax(elev),flush=True)
def report():
    meta=space_data()
    for k in ('hill','temple','shrine_hall'):
        grid=load_grid(k);p=set(map(tuple,grid['seen']))
        q={tuple(o):loc(k,*o)for o in p}
        n=sorted([(abs(z-q[(u+i,v+j)][2]),(u,v),(u+i,v+j))for(u,v),(x,y,z) in q.items()for i,j in [(1,0),(0,1)]if (u+i,v+j)in q],reverse=True)
        print(k,len(n),n[:5],sum(r[0]>.215 for r in n))
        meta[k].update(neighbours=len(n),max_rise=n[:5])
    print('接口',stage_offset(),loc('hill',17.5,4.5),loc('temple',104.5,12.5))
    dump(HERE/'game/maps/spatial_bounds.json',meta)
if __name__=='__main__':
    WORK.mkdir(exist_ok=True,parents=True)
    for k in ['hill','temple']:construct(k)
    report()
