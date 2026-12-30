"""恢复南堤山口，修复分区裁切后缺口。三态共用真实接壤轮廓与连续水网。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from shoals import *
import json,hashlib
from sounding import stage19,test19
from math import hypot
from collections import defaultdict

def inlet(s):
    # 南口不是海平线。把已重开的岛版山道接在南堤尾部，保持世界坐标并打包材质。
    folder=D/'cove05'
    path=folder/'island.blend'
    meta=json.loads((folder/'island_scout.json').read_bytes())
    assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['project']
    trim=objects(s,'outside.ferns')
    remove([o for o in trim if max(q.y for q in world(o))<-119.8])
    col=getcol(s,'outside.foreshore')
    names=['坳底','花径与落英 · 山脚','峡谷壁与林木','峡谷壁与林木 · 临溪侧','溪石与岩层','野草 · 护岸短莎','山坳紫檀干','林隙细枝','叶片 · 栲与小青竹','蕨叶 · 湿崖']
    with bpy.data.libraries.load(str(path),link=False)as(src,dst):
        dst.objects=[n for n in src.objects if n.partition('.')[0] in names]
    keep=Counter()
    for ob in dst.objects:
        if ob is None or ob.get('part')!='island.ravine':continue
        col.objects.link(ob)
        ob['part']='outside.approach'
        ob['出处']='南端与石堤共轴。接续自仙灵岛常态山口。'
        keep[title(ob)]+=1
    assert keep['坳底']==1 and keep['峡谷壁与林木']>=1 and keep['山坳紫檀干']>=10,keep
    bpy.context.view_layer.update()
    print('已重接南堤',keep,flush=True)
    return {'source':meta['project'],'components':dict(keep)}

def promontory(s):
    col=getcol(s,'outside.foreshore')
    # 原草带本身只是一层薄壳。移出这一段，另建伸入湖底的整块山嘴。
    old=[o for o in objects(s,'outside.foreshore')if title(o)=='随岸湿坡'and max(v.y for v in world(o))<-116]
    remove(old)
    base=finish('松石滩头',['121F1E','29362C','465036','6C7540'],1.014,145,.0043,(.467,.7),(1.3,1.13,1.84),moss='3C522F',damp=True)
    air(base,16,68,.645)
    rocks=[]
    for i,c in enumerate([['171D1D','3D4137','5E6154','80806C'],['151C1D','354338','4E583C','828768'],['111A19','313832','565443','8D8B71']]):
        r=finish('林湾浸岩'+str(i),c,1.19,123,.014,(.379,.721),(1,1.2,2.35),damp=True,moss='46502B')
        air(r,15,74,.674);rocks.append(r)
    # 近水处平缓起伏，外段沉到水面下。所有边缘都要低于本图最低水位。
    def altitude(x,y):
        t=sin(y*.611+x*.224)+.33*cos(1.43*x)+.263*sin(y*1.912)
        east=-48.45+.87*t+1.84*sin(y*.316)
        w=min(east-x,x+71,-114.03+.51*t+.68*cos(x)-y,y+186)
        p=min(1,max(0,w/3.1));p=p*p*(3-2*p)
        return -1.354+p*(2.13+.167*sin(x*.83+y*.322)+.081*cos(y*2.548+x*.686)+.144*sin(x*1.85-y*.84)+.055*sin(x*3.11+y*2.48))
    pts=[];fs=[];nx=137;ny=266
    for j in range(ny+1):
        for i in range(nx+1):
            x=-73.2+31.12*i/nx;y=-189.6+78.3*j/ny;z=altitude(x,y)
            pts.append((x,y,z));p=len(pts)-1
            if i and j:fs.append((p-nx-2,p-nx-1,p,p-1))
    coast=Work(col,'outside.foreshore').mesh('林岩岸脚',pts,fs,base,True)
    g=Earth(None)
    for i in range(630):
        if i%3==0:
            x=random.uniform(-67,-49);y=random.uniform(-118.38,-114.5)
        else:
            y=random.uniform(-169.1,-117.1);x=random.uniform(-53.7,-45.1)
        z=altitude(x,y)
        if z<-.85:continue
        a=random.uniform(.18,1.39)
        g.rock(random.choice(rocks),(x,y,min(.22,z-.038)),(a,a*random.uniform(.71,1.75),a*random.uniform(.42,.858)),11,7,.243)
    unpack(g,col,'outside.foreshore','岸线风化层')
    return len(old)

def depth(x,y):
    # 池中睡莲贴近水面。沿桃坞和入口的台阶缓退到原有高程，外海及远岸不改。
    h=np.clip(np.minimum(np.minimum((y+123.1)/4.92,(-y-48.3)/9.5),np.minimum((x+86)/8.5,(-x-3)/5.5)),0.,1.)
    return .194*h*h*(3-2*h)

def liftwater(s):
    sea=next(o for o in objects(s,'outside.ocean')if title(o)=='外海及莲湖')
    def sculpt(o):
        if o.type!='MESH':return
        if o.data.users>1:o.data=o.data.copy()
        v=np.empty((len(o.data.vertices),3),np.float32)
        o.data.vertices.foreach_get('co',v.ravel())
        a=np.asarray(o.matrix_world);w=v@a[:3,:3].T+a[:3,3]
        w[:,2]+=depth(w[:,0],w[:,1])
        b=np.asarray(o.matrix_world.inverted())
        o.data.vertices.foreach_set('co',np.ascontiguousarray(w@b[:3,:3].T+b[:3,3],np.float32).ravel())
        o.data.update()
    sculpt(sea)
    # 同步花萼、蕊和伴生的水草。可行走叶的正面及其世界标高不动。
    for o in objects(s,'maze.flora'):
        if o.type!='MESH':continue
        if len(o.data.vertices)>1045 or o.dimensions.x>1.:sculpt(o)
        else:
            c=centre(o)
            o.location.z+=float(depth(c.x,c.y))
    bpy.context.view_layer.update()
    return sea

def ribs(s,renew=False):
    g=Earth(None)
    a=finish('莲梗斑节',['1A281B','263F22','414824','837C43'],13.1,160,.00047,(.31,.53),coat=.098)
    green=finish('睡莲支脉',['172D21','354D31','627530','8A9242'],7.6,128,.00036,(.353,.536),coat=.151)
    yellow=finish('赭叶经脉',['431E15','733925','9F6631','C99450'],7.6,128,.00036,(.318,.517),coat=.192)
    by=Counter()
    for tag in ['maze.green','maze.ferry']:
        others=objects(s,tag)
        col=next((o.users_collection[0]for o in others if 'cell'in o),None)
        remove([o for o in others if o.name.startswith('根茎及纹脉')])
        if col is None:
            assert tag=='maze.ferry' and not any(title(o)=='接驳赭叶' for o in objects(s,tag))
            continue
        for o in objects(s,tag):
            if title(o)not in ('浮行叶','接驳赭叶'):continue
            if o.data.users>1:o.data=o.data.copy()
            verts=o.data.vertices
            n=(len(verts)-2)//8
            assert n in (24,37) and 8*n+2==len(verts)
            v=lambda i:o.matrix_world@verts[i].co
            def point(i,j):return v(1+j*n+i)
            # 下翻边与细小的背筋。去除把叶片做成厚碗的体块。
            for j,d in enumerate(()if renew else(.008,.025,.047,.124)):
                for i in range(n):verts[1+(4+j)*n+i].co.z+=d-(.005,.010,.015,.031)[j]
            verts[-1].co.z=-.054
            o.data.update()
            root=v(0);d=random.uniform(-pi,pi)
            g.rod(a,root+V((0,0,-.019)),root+V((.057*cos(d),.057*sin(d),-.491)),.023,.014,9)
            g.rod(a,root+V((0,0,-.037)),root+V((0,0,-.116)),.054,.019,11)
            colr=green if tag=='maze.green'else yellow
            for i in range(0,n,2):
                radii=[root]+[point(i,j)for j in (0,1,2,3)]
                for j,(p,q)in enumerate(zip(radii,radii[1:])):
                    lift=V((0,0,.00093))
                    g.rod(colr,p+lift,q+lift,.0039-.00077*j,.00314-.00077*j,5)
                if 0<i<n-1 and i%4==0:
                    for dd in (-1,1):
                        g.rod(colr,radii[2]+V((0,0,.0009)),point(i+dd,2),.00141,.00036,4)
            by[tag]+=1
        r=unpack(g,col,tag,'根茎及纹脉 · 水面卷缘')
        for o in r:o['support']=True
    return dict(by)

def neck(s):
    shader=next(o.active_material for o in objects(s,'maze.platforms')if title(o)=='石阵心' and o.active_material)
    deck=[o for o in objects(s,'maze.neck') if title(o)=='烟青铺板' and centre(o).y<-108]
    for o in deck:put(o,shader)
    assert len(deck)==42,len(deck)
    # 石梁两侧的两皮石块由真实几何形成错缝，入水脚略宽。
    g=Earth(None);col=getcol(s,'maze.neck')
    stone=[o.active_material for o in objects(s,'maze.platforms') if title(o)=='淹水错缝'][:15]
    for side in (-1,1):
        for row in range(2):
            count=15+row
            for j in range(count):
                y=-119.88+9.104*(j+.5)/count;h=9.104/count-.012
                x=-33.67+side*(1.073+row*.009);z=-.157-.153*row
                vv,ff=g.bins[random.choice(stone)]
                idx=len(vv)
                for dz in (-.078,.078):
                    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):vv.append((x+u*.074,y+v*h*.5,z+dz))
                for face in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                    ff.append(tuple(idx+i for i in face))
    for o in unpack(g,col,'maze.neck','南堤湿石侧壁'):
        for f in o.data.polygons:f.use_smooth=False
        b=o.modifiers.new('旧石钝棱','BEVEL');b.width=.006;b.segments=2
        o['support']=True

def check(s,m):
    src=m['湖岸复原']
    assert len(objects(s,'outside.approach'))==sum(src['source']['components'].values())
    sea=next(o for o in objects(s,'outside.ocean')if title(o)=='外海及莲湖')
    crest=next(o for o in objects(s,'outside.foreshore')if title(o)=='林岩岸脚')
    rim=[p.co.z for p in crest.data.vertices if p.index%138 in (0,137)or p.index//138 in(0,266)]
    assert max(rim)<-.87
    stems=Counter()
    for tag in ['maze.green','maze.ferry']:
        for o in objects(s,tag):
            if title(o)in ('接驳赭叶','浮行叶'):
                stems[tag]+=1
                assert -.056<o.data.vertices[-1].co.z<-.052
    assert dict(stems)==src['ribs']
    south=[o for o in objects(s,'maze.neck')if title(o)=='烟青铺板' and centre(o).y<-108]
    assert len(south)==42
    # 分开测堤尾与山道末端；沿真人通行轴线不得露水或存在空缺。
    track=surface(south+[o for o in objects(s,'outside.approach')if title(o)=='坳底'or o.name.startswith('花径与落英')]+[o for o in objects(s,'maze.neck')if title(o)=='桥板下石梁'])
    z=[]
    for x in [-34.,-33.67,-33.34]:
        for y in np.linspace(-121,-118,87):
            hit=track.ray_cast((x,y,1.5),(0,0,-1),1.76)[0]
            if hit is None:raise AssertionError(('山口出现缺口',x,y))
            z.append(hit[2])
    assert min(z)>-.105 and max(z)<.103,(min(z),max(z))
    return dict(capeEdge=max(rim),sandbar=src['source']['source'],ribs=dict(stems),southSurface=len(south),probe=len(z),approachZ=[min(z),max(z)])
def dress(s,m,k):
    random.seed(719160)
    source=inlet(s);trim=promontory(s)
    if k=='maze_open':stage19(s,m)
    water=liftwater(s)
    neck(s)
    m['湖岸复原']=dict(ribs=ribs(s),source=source,rim=trim,water=.194)
    bpy.context.view_layer.update()
    result=check(s,m)
    if k=='maze_open':print('通桩',test19(s,m),flush=True)
    print('堤口',k,result,flush=True)
    s['南堤']='接石隙山口，侧壁两皮错缝。地面与浮叶按原实走坐标，远岸树石由地形推断。'
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        if (folder/(k+'.blend')).exists():raise FileExistsError(k)
        _,m,s=load(src,k)
        dress(s,m,k)
        persist(folder,k,s,m)
