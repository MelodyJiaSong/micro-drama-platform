"""树林、墓碑、砾径。保留首访与安葬后造墓单元的原始位置，统一两态坐标。"""
import sys,os,math,random
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from math import sin,cos,tau,pi
from mathutils import Vector as V,Matrix,noise
import bpy,bmesh
from levels import persist,load,D,save
from stonefinish import swamp,put
from inscription import engrave,verify
from supports import touch

def replace(o,points,quads,material,smooth=True):
    g=bpy.data.meshes.new(o.name+' · 实体')
    g.from_pydata(points,[],quads);g.update()
    if smooth:g.polygons.foreach_set('use_smooth',[True]*len(g.polygons))
    g.materials.append(material)
    o.data=g
    put(o,material)
    return o

def extend(out,ring,prev,fs,cap=False):
    cnt=len(ring);index=len(out)
    out.extend(ring)
    if prev is not None:
        fs.extend((prev+i,prev+(i+1)%cnt,index+(i+1)%cnt,index+i) for i in range(cnt))
    else:fs.append(tuple(reversed(range(index,index+cnt))))
    if cap:fs.append(tuple(range(index,index+cnt)))
    return index

def bark(trunks,mat):
    def seq(ob):return int(ob.name.partition('.')[2] or 0)
    parts=sorted(trunks,key=seq)
    assert len(parts)%6==0
    drop=[];report=[]
    for t in range(0,len(parts),6):
        rng=random.Random(1031+t)
        runs=parts[t:t+6];base=runs[0]
        knots=[o.matrix_world@V((0,0,min(p.co.z for p in o.data.vertices)))for o in runs]
        tips=[o.matrix_world@V((0,0,max(p.co.z for p in o.data.vertices)))for o in runs]
        residual=max((a-b).length for a,b in zip(tips,knots[1:]))
        assert residual<.003,(base.name,residual)
        knots.append(tips[-1])
        mesh=[];faces=[];prev=None
        local=base.matrix_world.inverted()
        seed=t*.4631
        # 用共享截面连续放样，旧关节仍是树干中心的插值点。
        count=48
        for i in range(count+1):
            u=min(i//8,5);a=i/8-u
            p0,p1,p2,p3=[knots[max(0,min(6,j))]for j in (u-1,u,u+1,u+2)]
            c=.5*(p1*2+(p2-p0)*a+(p0*2-p1*5+p2*4-p3)*a*a+(-p0+p1*3-p2*3+p3)*a**3)
            r=.155-.115*(i/count)
            rr=[]
            for l in range(32):
                b=tau*l/32
                root=.038*math.exp(-i*.49)*(1+.64*cos(5*b+seed))
                rad=r*(1+.052*sin(b*5+seed+c.z*.61)+.035*sin(b*11+c.z*.475)+.018*cos(b*13-c.z*.78)) + root
                rr.append(local@(c+V((cos(b)*rad,sin(b)*rad,0))))
            prev=extend(mesh,rr,prev,faces,i==count)
        for k in range(5):
            b=k*tau/5+rng.uniform(-.3,.3)+seed
            n=V((cos(b),sin(b),0));cross=V((-sin(b),cos(b),0))
            prev=None
            for i in range(7):
                a=i/6;r=.076*(1-a)+.008
                c=knots[0]+n*(.071+.325*a)+cross*(sin(a*4)*.037)+V((0,0,.112+.25*(1-a)**3-.062*a))
                ring=[local@(c+cross*(r*cos(j*tau/9))+V((0,0,r*sin(j*tau/9))))for j in range(9)]
                prev=extend(mesh,ring,prev,faces,i==6)
        replace(base,mesh,faces,mat)
        base['接缝修复']='七个原始端点，四十八个相连截面，连续起伏树皮和五条板根'
        drop.extend(runs[1:])
        report.append(dict(name=base.name,knots=[list(v)for v in knots],separation=residual,faces=len(faces)))
    bpy.data.batch_remove(ids=drop)
    return report

def cobbles(o,mat,i):
    old=o.data.vertices
    assert len(old)%18==0
    pts=[];fs=[]
    rng=random.Random(2817+i)
    for k in range(0,len(old),18):
        p=[old[k+j*3].co.copy()for j in range(6)]
        c=sum(p,V())/6
        top=rng.uniform(-.0215,-.0046)
        if rng.random()<.074:top-=.004
        r=(p[0]-c).xy.length
        radius=max((a-c).xy.length for a in p)
        stretch=rng.uniform(.5,.96)
        b=rng.uniform(0,tau);pitch=rng.uniform(-.0048,.0048)
        n=rng.randint(8,11)
        shape=[rng.uniform(.86,1.095)for j in range(n)]
        prev=None
        for j,(size,z)in enumerate(((.87,-.045),(1,-.023),(.827,-.007),(.502,-.0015),(.194,0))):
            ring=[]
            for l in range(n):
                rr=radius*size*shape[l]
                x=rr*cos(l*tau/n);y=rr*sin(l*tau/n)*stretch
                ring.append((c.x+x*cos(b)-y*sin(b),c.y+x*sin(b)+y*cos(b),top+z+pitch*size*sin(l*tau/n)+rng.uniform(-.0009,.0009)))
            prev=extend(pts,ring,prev,fs,j==4)
    replace(o,pts,fs,mat)
    o['卵石数']=len(old)//18
    return int(o['卵石数'])

def wear(o,depth,levels):
    if o.data.users>1:o.data=o.data.copy()
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=levels,use_grid_fill=True)
    bm.normal_update()
    for p in bm.verts:
        q=o.matrix_world@p.co
        delta=depth*(.75*noise.noise(q*4.3)+.37*noise.noise(q*13.1)+.23*noise.noise(q*39.6))
        p.co+=p.normal*delta
    bm.normal_update();bm.to_mesh(o.data);bm.free()
    for p in o.data.polygons:p.use_smooth=True

def litter(owner,materials):
    rng=random.Random(27124)
    U=rng.uniform
    for color in range(4):
        pts=[];fs=[]
        for i in range(1604):
            # Irregularly spaced tufts, pebbles and fallen leaves only inside the physical grass verge.
            x,y=U(-14,13),U(33.7,43.1)
            if i%3==0:x,y=U(-2.5,4.5),U(35,40.45)
            r=((x+.25)/2.8)**2+((y-35.32)/1.57)**2
            if r<1 and U(0,1)<.74:continue
            z=-.0248
            n=6
            if color<3:
                for j in range(rng.randint(2,6)):
                    b=U(0,tau);p=V((x+U(-.013,.013),y+U(-.018,.018),z-.0035))
                    v=V((cos(b),sin(b),0))*U(.021,.105)
                    w=V((-sin(b),cos(b),0))*U(.003,.009)
                    h=V((0,0,U(.024,.092)))
                    a=len(pts)
                    pts.extend([p-w*.32,p+w*.32,p+v*.43+h*.68-w,p+v*.43+h*.68+w,p+v+h*.77])
                    fs.extend(((a,a+1,a+3,a+2),(a+2,a+3,a+4)))
            else:
                b=U(0,tau);h=U(.017,.077);p=V((x,y,z+.0007))
                v=V((cos(b),sin(b),0))*h;w=V((-sin(b),cos(b),0))*.45*h
                a=len(pts)
                pts.extend((p-v,p-w+V((0,0,.006)),p,p+w+V((0,0,.0036)),p+v+V((0,0,.005))))
                fs.extend([(a,a+2,a+1),(a,a+3,a+2),(a+4,a+1,a+2),(a+4,a+2,a+3)])
        obj=bpy.data.objects.new('草丛 · 林下倒伏' if color<3 else '落叶 · 湿土间',bpy.data.meshes.new('林下'))
        owner.users_collection[0].objects.link(obj);obj['part']='tomb.tuft'
        replace(obj,pts,fs,[materials['rough'],materials['moss'],materials['soil'],materials['loam']][color],False)

def camera(scene,m,name,eye,target,lens=None,span=None):
    o=scene.objects.get(name)
    if not o:return
    o.location=eye;o.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
    if lens:o.data.lens=lens
    if span:o.data.ortho_scale=span
    meta=m['cameras'].setdefault(name,{})
    meta.update(camera=name,eye=list(eye),target=list(target),lens=o.data.lens,span=span,near=o.data.clip_start,ratio=.5625)

def arrange(scene,m):
    # Keep the wall behind the wide camera, south of the clearing boundary at y=32.5 m.
    for name in ('tomb','funeral_tomb'):
        camera(scene,m,name+'_plan',(-5.72,38.38,64),(-5.72,38.38,0),span=21.1)
        camera(scene,m,name+'_wide',(-5.72,32.96,6.74),(-5.72,38.62,.26),14.48)
    camera(scene,m,'mounds_plan',(-5.7,38.81,64),(-5.7,38.81,0),span=18.18)
    bpy.context.view_layer.update()

def remodel(scene,m,act=True):
    art=swamp()
    evidence={}
    records=list(scene.objects)
    trees=[];stones=0;index=0
    for o in records:
        tag=o.get('part','')
        if not tag.startswith('tomb.')or o.type!='MESH':continue
        n=o.name.split('.')[0]
        if n=='树干':trees.append(o)
        elif n=='墓道碎石':
            stones+=cobbles(o,art['pebbles'][index%4],index);index+=1
        elif n in ('东回转草径','西回转草径','墓园草地'):put(o,art['soil'])
        elif n=='覆土':
            wear(o,.029,3);put(o,art['hill'if tag.endswith('grave0')else 'loam'])
        elif n=='林后缓坡':
            wear(o,.52,3);put(o,art['boulder'])
        elif n in ('矮碑','碑心'):
            put(o,art['limestone'])
            for mod in o.modifiers:
                if mod.type=='BEVEL':mod.width=min(mod.width,.0085);mod.segments=4
        elif n in ('枝桠','草甸'):put(o,art['root'])
        elif n.startswith(('叶片','稀疏树冠','冢草')):
            put(o,art[['rough','soil','moss'][int(o.name.partition('.')[2]or 0)%3]])
    evidence['bedStoneCount']=stones
    print('卵石',stones,flush=True)
    evidence['woods']=bark(trees,art['root'])
    slab=scene.objects['碑心'];tag=scene.objects['墓碑阴文']
    evidence['engraving']=engrave(slab,tag,art['limestone'],art['inlay'])
    litter(scene.objects['墓园草地'],art)
    arrange(scene,m)
    if act:evidence['cast']=touch(scene,m,'tomb')
    m['memorialDetails']=evidence
    scene['灵月墓 · 阴刻']='恩師靈月之墓。原字模前盖为轮廓，槽深 4.2 mm，墨迹表面退入 3.94 mm。'
    scene['墓道与后园']='北为林地，南方七米为宫后墙。葬后仅在旧墓西侧障碍格覆土。广角与垂直俯拍同域。'
    return evidence

def build(src,ver,keys):
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        remodel(s,m)
        persist(folder,k,s,m)

if __name__=='__main__':build(*sys.argv[sys.argv.index('--')+1:][:2],sys.argv[sys.argv.index('--')+3:])
