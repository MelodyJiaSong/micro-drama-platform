"""根据近景翻样增加墓园地被、树皮、蕨类层次和偏侧透光。保留可见碑位和所有走位。"""
import sys,os,random,math
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,D
from memorial import camera
from supports import surface
from niche import V,Work,objects,bounds
from stonefinish import finish,put
from math import pi,tau,sin,cos,sqrt
import bpy,numpy as np

def scatter(c,tag,title,mats,pts,fs):
    if not pts:return
    o=Work(c,tag).mesh(title,pts,fs,mats[0])
    rng=np.random.default_rng(len(fs))
    for mat in mats[1:]:o.data.materials.append(mat)
    if len(mats)>1:o.data.polygons.foreach_set('material_index',rng.integers(0,len(mats),len(fs),dtype=np.int32))
    return o
def grasses(c,mats,seed,quartets):
    rng=np.random.default_rng(seed)
    # 每棵草从实测地面或墓丘起，细茎向光弯曲而非大块直竖叶卡。
    if not quartets:return 0
    p=np.array(quartets)
    n=len(p)
    b=rng.uniform(0,tau,(n,1))
    height=p[:,3:4]
    base=p[:,:3]
    axis=np.hstack([np.cos(b),np.sin(b),np.zeros_like(b)])
    half=np.hstack([-np.sin(b),np.cos(b),np.zeros_like(b)])*rng.uniform(.0007,.0027,(n,1))
    stem=np.hstack([np.zeros_like(b),np.zeros_like(b),height])
    bend=axis*height*rng.uniform(.34,1.28,(n,1))
    pts=np.stack([base+half,base-half,base+stem*.66+bend*.27-half*.74,base+stem*.66+bend*.27+half*.74,base+stem+bend],axis=1)
    i=np.arange(n,dtype=np.int32)[:,None]*5
    ob=Work(c,'tomb.tuft').mesh('野草 · 弯尖叶',pts.reshape(-1,3).tolist(),(i+np.array([0,1,2,4,3])).tolist(),mats[0])
    for m in mats[1:]:ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index',rng.integers(0,len(mats),n,dtype=np.int32))
    return n
def plant(c,mats,scene):
    rng=random.Random(273);U=rng.uniform;leaves=0
    for sector in range(4):
        pts=[]
        for i in range(14770):
            x=U(-16.7,14.87);y=U(32.7,43.7)
            if sector>=2:x=U(-3,5.8);y=U(34.55,41.22)
            if (x+.63)**2+(y-35.21)**2<.98 and rng.random()<.92:continue
            if 0<x<2 and 37.05<y<37.9 and abs(x-1)<.29:continue
            density=.53+.18*sin(6*x+2*cos(y*7))+.22*cos(x*1.63+y*3.8)
            if rng.random()>density:continue
            h=U(.013,.066) * (1+.12*sin(11*x)*cos(4*y))
            for j in range(rng.randint(3,7)):
                pts.append((x+U(-.033,.033),y+U(-.035,.035),-.027,h*U(.66,1.21)))
        leaves+=grasses(c,mats,410+sector,pts)
    mh=surface([o for o in scene.objects if o.name.startswith('覆土')and o.get('part')=='tomb.grave0'])
    pts=[]
    for i in range(10380):
        x,y=U(.458,1.542),U(37.241,38.77)
        res=mh.ray_cast((x,y,1),(0,0,-1),1.015)[0]
        if res is None:continue
        if y<37.363 and abs(x-1)<.239:continue
        pts.append((x,y,res.z-.003,U(.012,.052)))
    leaves+=grasses(c,mats,312,pts)
    return leaves
def groundcover(c,mats):
    rng=random.Random(933);U=rng.uniform
    n=0
    for idx in range(5):
        verts=[];fs=[]
        for _ in range(137):
            x=U(-16.59,14.55);y=U(42.38,44.12)
            if idx==3:x=U(-16.71,-15.62);y=U(34.46,42.3)
            if idx==4:x=U(12.11,14.16);y=U(35.19,43.61)
            h=U(.24,.77)
            for j in range(rng.randint(5,9)):
                az=U(0,tau);u=V((cos(az),sin(az),0));v=V((-sin(az),cos(az),0))
                H=h*U(.7,1.22);dia=U(.6,1.42)
                def at(f):return V((x,y,-.043+H*(1.64*f-1.27*f*f)))+u*(dia*H*f)
                old=None
                for a in range(17):
                    f=a/16;orig=at(f);j0=len(verts)
                    verts.extend([orig-v*.002,orig+v*.002])
                    if old is not None:fs.append((old,j0,j0+1,old+1))
                    old=j0
                    if f<.137:continue
                    width=H*(.036+.185*sin((f**.75)*pi))
                    for sign in (-1,1):
                        stem=orig+v*width*sign+u*(H*.117)+V((0,0,U(-.036,.037)))
                        k=len(verts)
                        verts.extend([orig,orig.lerp(stem,.42)+u*width*.109,stem,orig.lerp(stem,.46)-u*width*.107,orig.lerp(stem,.47)+V((0,0,.009))])
                        fs.extend([(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)])
                        n+=1
        scatter(c,'tomb.memorial','蕨叶 · 林下复叶',mats,verts,fs)
    return n
def forest(c,mats,wood):
    from bronzework import sweep
    rng=random.Random(3391);U=rng.uniform
    W=Work(c,'tomb.edge')
    for j in range(57):
        ctr=V((U(-19,16),U(44.83,50.84),-.31))
        drift=V((U(-1.37,1.52),U(.04,.76),0));top=U(4.8,8.2);r=U(.085,.224)
        pts=sweep([ctr,ctr+drift*.23+V((0,0,top*.216)),ctr+.54*drift+V((U(-.58,.58),.067,top*.54)),ctr+drift+V((0,0,top))],7)
        W.tube('林后乔木',pts,[r*(1.0+.55*math.exp(-a*1.32)-.77*a/(len(pts)-1))for a in range(len(pts))],wood,n=18)
        patches=[];fs=[]
        for l in range(9):
            a=U(0,tau);u=V((cos(a),sin(a),0))
            anchor=pts[rng.randint(6,19)]
            tip=anchor+u*U(1.22,2.73)+V((0,0,U(.57,2.16)))
            knots=sweep([anchor,anchor.lerp(tip,.26)+V((.17,-.03,.18)),anchor.lerp(tip,.73)+V((-.13,.07,-.13)),tip],4)
            W.tube('林后细枝',knots,[r*(.44-.403*i/(len(knots)-1))for i in range(len(knots))],wood,n=9)
            for q in range(117):
                pt=tip+V((U(-.83,.83),U(-.84,.84),U(-.49,.49)))
                a=U(-pi,pi);size=U(.103,.224)
                d=V((cos(a),sin(a),U(-.444,.511)))*size;w=V((-sin(a),cos(a),U(-.495,.488)))*size*U(.21,.48)
                i=len(patches);patches.extend([pt,pt+d*.51+w,pt+d,pt+d*.47-w,pt+d*.46+V((0,0,.029))])
                fs.extend([(i,i+1,i+4),(i+1,i+2,i+4),(i+2,i+3,i+4),(i+3,i,i+4)])
        scatter(c,'tomb.edge','稀疏树冠 · 深林',mats,patches,fs)
def focus(scene,m):
    # 靠南的机位仍在墙内北侧，最西与最东两碑以现场投影检查读数。
    for name in ('tomb','funeral_tomb'):
        camera(scene,m,name+'_wide',(-5.72,32.883,2.13),(-5.72,38.67,.56),11.39)
        camera(scene,m,name+'_front',(2.026,34.811,.925),(.905,37.681,.378),34.36)
        camera(scene,m,name+'_reverse',(.981,40.303,1.452),(1,34.738,-.139),27.8)
        camera(scene,m,name+'_side',(-1.05,35.263,.875),(.871,37.839,.317),35.4)
    camera(scene,m,'course_tomb',(1.431,36.125,.487),(1,37.236,.246),47.1)
    for k in ['course_tomb','tomb_front','tomb_side','funeral_tomb_front','funeral_tomb_side']:
        ob=scene.objects.get(k)
        if not ob:continue
        ob.data.dof.use_dof=True
        ob.data.dof.focus_distance=(ob.location-V((1,37.207,.236))).length
        ob.data.dof.aperture_fstop=4.25 if k=='course_tomb'else 3.35
        m['cameras'][k].update(focus=ob.data.dof.focus_distance,fnumber=ob.data.dof.aperture_fstop)
    bpy.context.view_layer.update()
def refine(s,m):
    soil=finish('草坡 · 腐殖苔面',['17231D','354637','5E6A43','869351'],4.3,168,.0031,(.571,.86),(1.16,1.23,1.62),moss='57603A')
    frond=[finish('蕨纹'+str(i),t,6.12,285,.00087,(.39,.71),(1.4,1.14,1.32),coat=.063)for i,t in enumerate((
        ['111A11','243522','46613A','758249'],['19241A','33462A','526732','758C55'],['212A20','475032','657847','9C9466']))]
    bark=finish('林后苍树',['191A14','292D21','454536','6E674C'],3.25,238,.0038,(.58,.77),(2.7,2.7,.81),moss='39492C')
    grass=objects(s,'tomb.soil')
    c=s.objects['墓园草地'].users_collection[0]
    for o in grass:
        if o.name.startswith(('墓园草地','东回转草径','西回转草径')):put(o,soil)
        if o.name.startswith('墓道碎石'):
            mat=o.material_slots[0].material
            for node in mat.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED':
                    node.inputs['Coat Weight'].default_value=.066
    for o in objects(s,'tomb.grave0'):
        if o.name.startswith('覆土'):put(o,soil)
    for o in list(s.objects):
        if o.get('part')=='tomb.memorial'and o.name.startswith('草甸'):
            # 丛枝的交节不是树干本身。给林沿实体枝加一圈低蕨。
            put(o,bark)
        if o.get('part')=='tomb.tuft'and o.name.startswith('叶片 · 覆冢细草'):
            o.scale.z*=.94
    for l in s.objects:
        if l.type=='LIGHT' and l.get('part')=='lights.tomb':
            l.data=l.data.copy();l.data.energy*=.521
            print('旧灯',l.name,list(l.location),l.data.energy,flush=True)
    for name,eye,look,diam,power,color in [
        ('背阴树隙',(5.67,41.11,5.97),(-1.71,38.04,.071),3.52,1380,(.847,.948,1)),
        ('山间散射',(-7.43,38.29,6.23),(-6.33,38.21,.045),9.76,1180,(.893,.943,1)),
        ('碑侧拂光',(-1.22,35.37,2.68),(1,37.79,.31),2.15,151,(1,.954,.824)),
        ('后园树影',(-11.08,44.51,4.36),(-8.987,41.35,1.24),3.74,555,(.826,.948,1)),
        ('林隙冷光',(1.336,46.12,3.58),(2.783,43.21,1.62),6.48,792,(.681,.875,1)),
        ('墙下回光',(-1.13,35.6,3.32),(1.53,32.1,.4),5.61,220,(.731,.815,.933))]:
        d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=diam
        o=bpy.data.objects.new(name,d);c.objects.link(o);o['part']='lights.tomb'
        o.location=eye;o.rotation_euler=(V(look)-V(eye)).to_track_quat('-Z','Y').to_euler()
    focus(s,m)
    leaves=plant(c,frond,s);print('地被',leaves,flush=True)
    ferns=groundcover(c,frond);print('蕨',ferns,flush=True)
    forest(c,frond,bark)
    m['memorialDetails']['understorey']=dict(leaves=leaves,fronds=ferns,secondRow=57)
    bpy.context.view_layer.update()
if __name__=='__main__':
    src,v,*keys=sys.argv[sys.argv.index('--')+1:]
    path=D/v;path.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        refine(s,m)
        persist(path,k,s,m)
