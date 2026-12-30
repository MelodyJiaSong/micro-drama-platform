"""清泉室，依池沿与实景花位制作池边近景。正对水阶左近两莲，右远一莲，另留两枚小红苞。"""
from niche import *
from bronzework import pavement
from stonefinish import rgb
import random

def lacquer(name,colour,rough,metal=0,light=0):
    mat=bpy.data.materials.get(name)
    if mat:return mat
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    mat.diffuse_color=rgb(colour)
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=mat.diffuse_color[:]
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    if light:bs.inputs['Subsurface Weight'].default_value=light
    return mat

def polish(s):
    # 很浅的凸面，周边反射到高侧窗。镜背、扣边和吊点的位置不变。
    o=s.objects['暗铜面']
    rim=s.objects['窄边线'];outer=s.objects['铜扣边']
    center=centre(o);protrude=-1 if center.y>29 else 1
    cen=centre(rim)
    mat=finish('打磨铜镜',['575D55','868E83','C7CBC3','E8DBC1'],6.9,470,.0000019,(.056,.128),metal=.962,coat=.091)
    put(o,mat)
    dark=finish('铜镜 · 旧金包沿',['40332B','675334','AD8E63','C4B190'],14,363,.00022,(.24,.42),metal=.766)
    put(rim,dark);put(outer,dark)
    c=Work(o.users_collection[0],o['part'])
    vs=[];fs=[];N=128;rings=36
    for j in range(1,rings+1):
        r=j*.2965/rings
        for t in range(N):
            a=t*tau/N;vs.append((cen.x+cos(a)*r,cen.y+protrude*(.002+.036*(1-(r/.2965)**2)),cen.z+sin(a)*r))
            if j==1:continue
            k=(j-1)*N+t;z=(j-1)*N+(t+1)%N
            face=(k-N,k,z,z-N)
            fs.append(face if protrude<0 else tuple(reversed(face)))
    vs.append((cen.x,cen.y+protrude*.038,cen.z))
    for i in range(N):
        face=(len(vs)-1,i,(i+1)%N)
        fs.append(face if protrude<0 else tuple(reversed(face)))
    mirror=c.mesh('铜镜弧面',vs,fs,mat,True)
    return dict(center=list(center),rim=list(cen),face=bounds([mirror]),sag=.036,normal=[0,protrude,0])
def flower(W,p,f,petal,core,stem,red=False,anchor=False):
    x,y=p
    c=V((x,y,.153))
    base=V((x-.017,y+.009,.032))
    name='花茎'if anchor else '花茎 · 清芬'
    ob=W.tube(name,[(0,0,0),(.008,-.006,.043),c-base],[.0045*f,.0039*f,.0031*f],stem,n=10)
    ob.location=base
    if anchor:assert ob.name=='花茎'
    W.ell('莲心',c,(.018*f,.018*f,.014*f),core,n=28,l=10)
    if not red:
        for j in range(23):
            t=j*tau/23;u=V((cos(t),sin(t),0))
            top=c+u*.0165*f+V((0,0,.022*f))
            W.tube('蕊点',[c+u*.0119*f,top],.00075*f,core,n=6)
            W.ell('蕊点',top,(.00192*f,.00192*f,.0039*f),core,n=8,l=7)
    rng=random.Random(17)
    for j,count in enumerate((13,11,8)if not red else (7,6)):
        for b in range(count):
            angle=tau*b/count+.65*j+rng.uniform(-.063,.063)
            u=V((cos(angle),sin(angle),0));v=V((-sin(angle),cos(angle),0))
            length=(.104-.024*j)*f*rng.uniform(.92,1.081)
            height=(.039+.012*j)*f*rng.uniform(.84,1.12)
            if red:length*=.307;height*=2.51
            pts=[];fs=[]
            for i in range(15):
                t=i/14
                for h in range(9):
                    w=h/4-1
                    width=(.024-.0027*j)*f*(.024+sin(pi*t)**.762)
                    if red:width*=.83
                    k=len(pts)
                    z=height*(.48*t+.52*t*t)+.0075*f*(w*w-.12)*sin(pi*t)+.005*f*(j-1)
                    d=c+u*(.003+t*length)+v*(w*width)+V((0,0,z))
                    pts.append(d)
                    if i and h:fs.append((k-10,k-1,k,k-9))
            o=W.mesh('莲瓣',pts,fs,petal[0],True)
            for mat in petal[1:]:o.data.materials.append(mat)
            for i,q in enumerate(o.data.polygons):
                t=i//8;q.material_index=(2 if t>=13 else 1 if t>=11 or (i%8 in (0,7)and t>8)else 0)
            mo=o.modifiers.new('柔边','SOLIDIFY');mo.thickness=.00036
    return list(c)
def pad(W,spot,idx,leaf,vein):
    x,y,r=spot
    a0=idx*2.93
    center=V((x,y,.137))
    def pt(t,a):
        d=r*t*(1+.033*sin(5*a)+.018*sin(a*21))
        return center+V((d*cos(a),d*sin(a),.012*t*t+.004*t*(cos(a*3)-.567*sin(7*a))+.0014*sin(27*a)*t))
    ns=94;nr=15
    pts=[];fs=[]
    for j in range(nr+1):
        for i in range(ns):
            a=a0+i*(tau-.186)/(ns-1)
            k=len(pts);pts.append(pt((.063+j)/(nr+.063),a))
            if i and j:fs.append((k-ns-1,k-1,k,k-ns))
    ob=W.mesh('浮叶',pts,fs,leaf,True)
    mo=ob.modifiers.new('叶缘厚度','SOLIDIFY');mo.thickness=.00056
    for i in range(19):
        a=a0+(tau-.186)*i/18
        W.tube('浮叶脉',[pt(.03+j*.078,a)+V((0,0,.00013))for j in range(13)],[.000742-.000046*j for j in range(13)],vein,n=5)
    rng=random.Random(idx)
    drops=lacquer('荷盘 · 水滴','BCCEB8',.083,.47)
    for j in range(9):
        d=rng.uniform(.00051,.0027)
        W.ell('浮叶水珠',pt(rng.uniform(.08,.89),a0+rng.uniform(0,tau-.2)),(d,d,d*.68),drops,n=9,l=6)
def aquatic(s):
    pieces=objects(s,'clearwell.water')
    old=[o for o in pieces if o.name.startswith(('莲瓣','莲心','花茎','蕊点','浮叶'))]
    W=Work(s.objects['花茎'].users_collection[0],'clearwell.water')
    bpy.data.batch_remove(ids=old)
    l=finish('莲叶 · 暗面脉络',['142C1A','374D2A','6A793F','9A9363'],13,391,.00016,(.33,.51),coat=.17)
    v=lacquer('荷叶 · 叶脉','6C7847',.576)
    stem=lacquer('荷 · 碧茎','445C38',.45)
    gold=lacquer('莲蓬 · 金蕊','D6A042',.378,.1)
    ivory=[lacquer('白莲 · '+str(i),color,.366,.0,.055)for i,color in enumerate(['F2E7CF','E8CDC0','C89591'])]
    pink=[lacquer('红苞 · '+str(i),color,.425,.0,.067)for i,color in enumerate(['AD3936','D36048','EEAD8B'])]
    locations=[((3.677,29.511),.944),((3.944,30.051),.841),((5.337,30.714),.856)]
    blooms=[flower(W,xy,r,ivory,gold,stem,anchor=j==0)for j,(xy,r)in enumerate(locations)]
    buds=[flower(W,xy,.371,pink,gold,stem,red=True)for xy in [(3.803,29.627),(3.866,29.745)]]
    pads=[(3.253,29.646,.141),(3.838,29.067,.184),(4.258,29.572,.192),(5.038,30.491,.136),(5.521,30.263,.12)]
    for i,p in enumerate(pads):pad(W,p,i,l,v)
    water=s.objects['水光'];mat=water.material_slots[0].material.copy();put(water,mat)
    if mat.use_nodes:
        for bs in mat.node_tree.nodes:
            if bs.type=='BSDF_PRINCIPLED':
                bs.inputs['Roughness'].default_value=.106
                bs.inputs['Coat Weight'].default_value=.26
            if bs.type=='BUMP':
                bs.inputs['Strength'].default_value=.293
    return dict(blooms=blooms,buds=buds,pads=pads,arrangement='向北面对水阶，左近双白莲、两枚小红苞，右远单白莲，掉头观察则相反。')
def mount(s,m,inst):
    patina=finish('池沿 · 湿润白麻石',['242826','574F48','847D70','C1B7A6'],4.21,225,.00124,(.256,.533),(1.03,1,1.234),coat=.152,moss='3C4D32',damp=True)
    pool=finish('池底 · 透青藻纹',['0B1615','243334','374E48','67817B'],4.26,152,.00071,(.26,.52),damp=True)
    tiles=finish('池周 · 暖灰花岗',['24221F','4B4943','827D70','B2AD9F'],2.479,265,.00114,(.244,.475),(1.137,1.114,1.45),coat=.246,damp=True)
    for o in objects(s,'clearwell.pool')+objects(s,'clearwell.steps'):
        put(o,pool if o.name.startswith('石池底')else patina)
    pavement(s,'clearwell',1,.0037,tiles)
    m['清泉镜']=polish(s)
    m['花位']=aquatic(s)
    c=s.objects['暗铜面'].users_collection[0]
    for j,(eye,tgt,width,height,power,col)in enumerate([
        ((.42,29.628,3.67),(4.297,31.089,.312),2.147,.538,174,(1,.952,.878)),
        ((8.643,30.88,3.333),(4.243,29.7,.32),1.99,.632,148,(.807,.926,1)),
        ((2.381,27.82,3.583),(4.31,32.211,1.461),1.554,.597,58,(.949,.961,1)),
        ((4.89,29.79,3.873),(3.39,29.62,.172),1.844,1.636,32,(1,.95,.912))]):
        d=bpy.data.lights.new('池室借光','AREA');d.energy=power;d.color=col;d.shape='RECTANGLE';d.size=width;d.size_y=height
        o=bpy.data.objects.new('池室借光',d);c.objects.link(o);o.location=eye;o.rotation_euler=(V(tgt)-V(eye)).to_track_quat('-Z','Y').to_euler();o['part']='lights.chambers'
    # 借药时相机从靠板 3 mm 的老机位前移到有实体余量的水阶上。
    for prefix in ('clearwell','cut_clearwell'):
        for suf,eye,look,lens in [
          ('front',(4.284,26.719,1.467),(4.284,30.512,.816),18.93),
          ('reverse',(4.286,31.684,1.746),(3.784,26.55,.881),17.62),
          ('side',(.736,26.651,1.264),(4.462,30.342,.636),24.1),
          ('wide',(2.26,26.643,1.413),(3.387,30.44,.774),15.754)]:
            camera(s,m,prefix+'_'+suf,eye,look,lens)
            if suf=='front':camera(s,m,prefix,eye,look,lens)
    for key,eye,look,lens in [
        ('poolside_front',(4.146,28.27,.595),(4.221,30.314,.681),23.8),
        ('poolside',(4.146,28.27,.595),(4.221,30.314,.681),23.8),
        ('poolside_reverse',(4.205,31.666,.563),(4.054,29.249,.433),24.3),
        ('poolside_side',(2.181,29.505,.503),(4.053,29.955,.302),26.7),
        ('poolside_wide',(6.477,27.476,.829),(3.989,30.201,.673),26.9)]:
        camera(s,m,key,eye,look,lens)
    camera(s,m,'poolside_plan',(4.284,30.088,17),(4.284,30.088,0),span=5.82)
    camera(s,m,'clearwell_plan',(5.04,29.17,16.25),(5.04,29.17,0),span=11.37)
    camera(s,m,'cut_clearwell_plan',(5.04,29.17,16.25),(5.04,29.17,0),span=11.37)
    bpy.context.view_layer.update()
    print('池室镜与花位',m['清泉镜'],m['花位']['blooms'],flush=True)
