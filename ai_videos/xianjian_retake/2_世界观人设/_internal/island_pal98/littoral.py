"""沿既定可行走区域重塑滩头。只为两种岛景实例做新版本，原船、航道与登埠轴线保留。"""
import sys,os,math,random
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
import bpy
from levels import D,load,persist,save
from memorial import camera,replace
from niche import Work,V,objects,centre
from ecology import place
from habitat import Earth,records
from stonefinish import finish,put
from monsoon import area
from math import tau,sin,cos,exp,sqrt
from mathutils.bvhtree import BVHTree
import numpy as np

def title(o):return o.name.split('.')[0]
def number(o):return int(o.name.partition('.')[2]or 0)
def world(o):return [o.matrix_world@V(b)for b in o.bound_box]
def getcol(s,part):return next(o for o in s.objects if o.get('part')==part).users_collection[0]
def unpack(g,c,part,stem):
    ans=[]
    for mat,(verts,faces)in g.bins.items():
        if verts:ans.append(Work(c,part).mesh(stem,verts,faces,mat,True))
    g.bins.clear()
    return ans
def remove(items):
    if items:bpy.data.batch_remove(ids=list(set(items)))
def detail(c,part,name,mats,verts,fs,colors):
    if len(fs)==0:return
    ob=Work(c,part).mesh(name,verts,fs,mats[0])
    for mat in mats[1:]:ob.data.materials.append(mat)
    ob.data.polygons.foreach_set('material_index',np.asarray(colors,np.int32))
    return ob
def crevice(c,part,mats,sites,seed):
    """每一丛有共同的根和倾角，沿石缝退到茎尖。"""
    if not sites:return 0
    r=np.random.default_rng(seed);u=r.uniform
    sites=np.asarray(sites,dtype=np.float32)
    pts=np.repeat(sites,r.integers(4,11,len(sites)),axis=0)
    n=len(pts);a=u(-math.pi,math.pi,(n,1))
    h=pts[:,3:4]*u(.35,1.22,(n,1));z=np.zeros_like(h)
    e=np.hstack([np.cos(a),np.sin(a),z]);d=np.hstack([-np.sin(a),np.cos(a),z])*u(.0012,.0037,(n,1))
    b=pts[:,:3]+np.hstack([u(-.036,.036,(n,2)),z-.009])
    v=np.hstack([z,z,h]);j=e*h*u(.15,1.28,(n,1))
    p=b+v*.71+j*.27
    vertices=np.stack([b-d,b+d,p+.64*d,p-.64*d,b+v+j],axis=1).reshape(-1,3)
    faces=np.arange(n*5,dtype=np.int32).reshape(n,5)[:,[0,1,2,4,3]]
    detail(c,part,'野草 · 护岸短莎',mats,vertices.tolist(),faces.tolist(),r.integers(0,len(mats),n))
    return n

def mats():
    bark=finish('盐雾 · 压黑木',['191B15','393329','51473B','958369'],2.57,329,.00285,(.352,.684),(4.54,4.58,.44),moss='51532F',damp=True)
    boards=[finish('潮木 · '+str(i),t,3.47,288,.00175,(.098,.461),(.162,6.435,4.33),coat=.39,moss='43472F',damp=True)for i,t in enumerate([
        ['110F0C','352F26','72614D','A69A81'],['111511','37362E','665B4A','997961'],['121410','3A3930','625446','927A57'],['181B16','393429','6D604B','9E8B6D']])]
    canoe=finish('渔舟 · 桐油木',['151616','393127','5E5041','A48157'],3.163,259,.0021,(.176,.452),(4.47,.162,3.34),coat=.21,damp=True)
    rope=finish('浸渍麻股',['2A241B','544633','887A5D','AD9463'],7.9,421,.00133,(.33,.72),(1.04,1.06,3.73),damp=True)
    rock=[finish('潮蚀 · '+str(i),t,1.45,172,.0051,(.292,.684),(1.21,1,1.87),coat=.134,moss='505734',damp=True)for i,t in enumerate([
        ['192424','3B4444','555854','99987C'],['1A2323','373C37','535447','878775'],['1B1A1B','33383A','515758','949188'],['1B2120','383D3A','5F6353','909076']])]
    sand=finish('砂土 · 潮沟',['161813','37312B','524E43','998973'],3.806,206,.0034,(.285,.755),(1.516,1.34,2.31),coat=.114,moss='3D4827',damp=True)
    green=finish('石缝 · 苇苔',['121E12','293426','485233','6F793B'],2.369,328,.003,(.452,.723),(1.13,1.389,1.534),moss='495527')
    grass=[finish('海风莎草'+str(i),t,7.01,211,.0006,(.39,.76),(1.16,1.11,2.15))for i,t in enumerate([
        ['10150C','283221','445732','687342'],['1A2412','3B4C26','5C7034','758447'],['121C16','31422B','5D6A40','959954'],['221F14','515331','797E42','A19361']])]
    return dict(board=boards,bark=bark,canoe=canoe,rope=rope,rock=rock,sand=sand,green=green,grass=grass)
def plankcoat(mat,idx):
    t=mat.node_tree;n=t.nodes;l=t.links
    shader=next(b for b in n if b.type=='BSDF_PRINCIPLED')
    pos=next(b for b in n if b.type=='NEW_GEOMETRY').outputs['Position']
    p=n.new('ShaderNodeTexNoise');p.location=(-834,-871);p.label='水分边界';p.inputs['Scale'].default_value=4.275+.119*idx;p.inputs['Detail'].default_value=7.1
    l.new(pos,p.inputs['Vector'])
    r=n.new('ShaderNodeMapRange');r.location=(-616,-893);r.label='渗水反光层'
    l.new(p.outputs['Fac'],r.inputs[0])
    for i,v in enumerate([.426,.572,.09,.88],1):r.inputs[i].default_value=v
    l.new(r.outputs[0],shader.inputs['Coat Weight'])
    shader.inputs['Coat Roughness'].default_value=.101
    col=shader.inputs['Base Color']
    tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.location=(-166,-849);tint.inputs[2].default_value=(.32,.39,.415,1)
    l.new(r.outputs[0],tint.inputs[0]);l.new(col.links[0].from_socket,tint.inputs[1]);l.new(tint.outputs[0],col)
def deck(s,m,art):
    boat=objects(s,'island.boat')
    c=s.objects['实木舷'].users_collection[0];W=Work(c,'island.boat')
    # 船身与岸平行。端点向海退少许，保持左右横座、船板和桨的相对位置。
    offset=V((.045,-.339,0));dead=[]
    for i,mat in enumerate(art['board']):plankcoat(mat,i)
    for o in boat:
        if o.name.startswith('船肋与麻绳') and ('席' in o.active_material.name or len(o.data.vertices)==320):
            dead.append(o);continue
        o.location+=offset
        if o.name.startswith(('实木舷','舱板')):put(o,art['canoe'])
        elif o.name.startswith(('船肋','木桨','桨叶')):put(o,art['bark'])
        elif o.name.startswith('横座'):put(o,art['board'][1])
    assert len(dead)==1,[o.name for o in dead]
    posts=[]
    for o in objects(s,'island.jetty'):
        name=title(o)
        if name in ('系缆桩','绞麻缆圈'):
            if abs(centre(o).y+210.537)<.18:
                dead.append(o);continue
            if name=='系缆桩':posts.append(o)
        if name=='登岛原木':put(o,art['board'][number(o)%4])
        elif name=='绞麻缆圈':put(o,art['rope'])
        else:put(o,art['bark'])
    assert len(posts)==4 and len(dead)==11,([list(centre(o))for o in posts],[o.name for o in dead])
    remove(dead);bpy.context.view_layer.update()
    post=max(posts,key=lambda o:centre(o).x-centre(o).y)
    x,y=centre(post).xy;hx,hy=centre(s.objects['实木舷']).xy
    # 以实测船尖和远端右桩重系。留一段下垂，缆绳两端均有实体接触。
    p=V((x+.066,y-.057,.178));q=V((hx-.015,hy-2.469,.138))
    rope=[p.lerp(q,i/68)-V((0,0,.289*sin(math.pi*i/68))) for i in range(69)]
    W.tube('系舟 · 下垂麻缆',rope,.0165,art['rope'],14)
    W.tube('系舟 · 船首双匝',[(hx+.056*cos(t*.181),hy-2.462+.059*sin(t*.181),.123+.000631*t)for t in range(79)],.0115,art['rope'],12)
    for n in range(3):
        helix=[]
        for i in range(316):
            a=n*tau/3+i*.453;u=i/315
            pt=p.lerp(q,u)-V((0,0,.289*sin(math.pi*u)))
            tangent=((q-p)-V((0,0,math.pi*.289*cos(math.pi*u)))).normalized()
            side=tangent.cross(V((0,0,1))).normalized()
            helix.append(pt+.012*(cos(a)*side+sin(a)*side.cross(tangent)))
        W.tube('系舟 · 扭股',helix,.0068,art['rope'],6)
    # 逐块嵌入端部与肌理，不在沙地上另叠一根板。
    for j in range(4):
        for a in posts:
            cx,cy=centre(a).xy
            W.tube('桩顶年轮',[(cx+(.011+j*.014)*(1+.062*cos(t*.4+j))*cos(t*tau/66),cy+(.0105+j*.014)*sin(t*tau/66),.32897)for t in range(66)],.00073,art['rope'],5,True)
    m['泊位']=dict(原船退移=list(offset),埠板数=19,系缆桩={o.name:list(centre(o))for o in posts},实体缆端=[list(p),list(q)],最小缆高=min(t.z for t in rope))
    print('泊位',m['泊位'],flush=True)
def littoral(s,m,art):
    # 实机岸缘外各留脚掌，埠面交界低于板底，其余以连续曲面向前没入水中。
    rng=random.Random(825);u=rng.uniform
    c=getcol(s,'island.landing');c2=getcol(s,'island.pebble')
    seen=records('coast')
    shore=[]
    for k in range(46,126):
        row=[v for n,v in seen if n==k]
        reach=max(row,default=(12 if k<49 else 20))
        if k in (73,74,75):reach=27
        x,y,_=place(15,k,reach)
        shore.append((x,y-.322))
    def boundary(x):
        # 翻越陡变点时向外展坡，不能削掉原版能走到的陆地。
        y=min(h+max(0,abs(x-t)-.309)**1.76*1.058 for t,h in shore)
        if -32.47<=x<=-30.33:y=max(y,-208.276)
        return y-.041-.051*sin(x*2.479+.44)-.037*cos(x*5.44)
    def top(x,y):
        dx=abs(x+33.67)
        if dx<1.117 and y<-207.731:return -.024-min(.402,(-207.731-y)*.468)
        b=boundary(x);bend=max(0,b-y)
        scour=2.76 if -32.49<x<-30.458 else .762
        return -.024-(scour+.084*cos(3*x))*bend**1.27
    # 重建 80 个相邻原网格条带的表面，完整取代旧直立崖面。
    faces=[];verts=[];ids=[]
    steps=677;span=shore[-1][0]-shore[0][0]+.612
    for i in range(steps+1):
        x=shore[0][0]-.306+span*i/steps
        y0=boundary(x)
        seq=[y0-1.78+j*.089 for j in range(21)]+[y0+.047,y0+.161,y0+.32,y0+.52,y0+.816]
        if abs(x+33.67)<1.24:seq.extend([-207.835,-207.798,-207.771,-207.742])
        else:seq.extend([y0+1.013,y0+1.258,y0+1.465,y0+1.835])
        seq=sorted(seq)+[max(seq)+.483,-201.3 if max(seq)<-202.1 else max(seq)+.932,-178.058]
        for j,y in enumerate(seq):
            z=top(x,y);n=len(verts);verts.append((x,y,z))
            if i and j:
                faces.append((n-len(seq)-1,n-1,n,n-len(seq)))
                ids.append(int(abs(x+33.67)<1.03+.14*sin(y*2.7)or y-y0<.12))
    # 固定顶点数据，余下沙滩以材质显露湿干差。
    remove(objects(s,'island.landing')+objects(s,'island.pebble'))
    ob=detail(c,'island.landing','浅滩草地',[art['green'],art['sand']],verts,faces,ids)
    ob['support']=True
    # 沙岩不放在泊位下。岸线是连续的，礁石密度随局部水线变化。
    g=Earth(None);inside=[place(15,x,y) for x,y in seen]
    walk=np.asarray([p.xy[:] for p in inside],dtype=np.float32)
    count=0
    random.seed(731)
    for i in range(1560):
        x=u(-51.1,-2.11)
        if -35.081<x<-30.124:continue
        h=boundary(x)
        y=h+u(-1.63,.55)
        if abs(x+33.67)<8.7:y+=.099*cos(5.12*x)
        gap=float(np.sqrt(((walk[:,0]-x)**2+(walk[:,1]-y)**2).min()))
        r=min(u(.123,1.166 if i%7==0 else .571),max(0,gap-.317)*.535)
        if r<.076:continue
        if x<-35 and x+1.61*r>-34.888 or x>-31 and x-1.56*r<-30.47:continue
        z=u(-.64,-.26);a=u(.7,1.24)
        g.rock(rng.choice(art['rock']),(x,y,z),(r,a*r,r*u(.58,1.265)),14,10,.289)
        count+=1
    unpack(g,c2,'island.pebble','潮石')
    total=0
    for j in range(3):
        tufts=[]
        for i in range(15890):
            x=u(-43.3,-23.4);y=u(-209.56,-191.71)
            if abs(x+33.67)<u(.662,1.318)or y<boundary(x)+.02:continue
            if rng.random()>.68+.23*sin(x*3.73)*cos(y*1.69):continue
            if abs(x+33.67)<1.41 and y<-207.56:continue
            tufts.append((x,y,-.024,u(.044,.231)))
        total+=crevice(c2,'island.pebble',art['grass'],tufts,757+j)
    # 沿中线铺细碎砂粒，石头嵌入土中。
    for i in range(2670):
        x,y=u(-35.73,-31.88),u(-207.664,-193.52)
        r=u(.0044,.042)
        g.rock(rng.choice(art['rock']),(x,y,-.028),(r,r*u(.47,1.231),r*u(.24,.44)),6,4,.17)
    unpack(g,c,'island.landing','浅滩 · 泥砂')
    m['泊位'].update(岸缘采样=steps+1,潮石组=count,细草=total)
    print('岸缘',count,total,flush=True)
    for o in objects(s,'island.groves'):
        if o.name.startswith('花径'):put(o,art['sand'])
    # 近岸补光与雾中侧光。远山沿南侧外海另起，实体山脊在 43 米外。
    area(s,c,'潮光 · 水面天光',(-34.41,-205.37,8.043),(-33.67,-209.67,-.055),(8.332,7.31),2925,(.837,.903,1))
    area(s,c,'潮光 · 竹林间',(-39.235,-195.553,6.676),(-33.8,-201.96,.18),(5.913,4.71),1839,(.831,1,.855))
    area(s,c,'潮光 · 侧溢',(-28.948,-202.635,3.876),(-33.8,-210.1,-.077),(4.16,2.73),968,(1,.891,.764))
    for o in s.objects:
        if o.name.startswith('潮光 · '):o['part']='lights.landing'
    x=-33.67
    camera(s,m,'landing_front',(x-.197,-216.283,1.53),(x+.218,-208.382,.149),32.67)
    camera(s,m,'landing_reverse',(x-.328,-201.77,1.832),(x+.144,-210.056,.169),29.7)
    camera(s,m,'landing_side',(-24.527,-211.057,1.72),(-33.337,-209.55,.208),34)
    camera(s,m,'landing_wide',(-38.998,-216.896,2.871),(-33.076,-208.622,.392),24)
    camera(s,m,'landing_plan',(-33.111,-210.286,43.12),(-33.111,-210.286,0),32,14.584)
    bpy.context.view_layer.update()
def contact(s,m):
    """含修饰器、含水线以下实体，求整个舟、两座、桨与缆绳对礁石与沙岸的三角面干涉。"""
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    def bvh(o):
        v=o.evaluated_get(deps);d=v.to_mesh()
        d.calc_loop_triangles()
        b=BVHTree.FromPolygons([v.matrix_world@p.co for p in d.vertices],[list(f.vertices)for f in d.loop_triangles],all_triangles=True)
        v.to_mesh_clear();return b
    hard=[o for o in objects(s,'island.pebble')+objects(s,'island.landing') if o.name.startswith(('潮石','浅滩'))]
    parts=[o for o in objects(s,'island.boat')if not o.name.startswith('桩顶年轮')]
    tests={ob.name:bvh(ob)for ob in hard};hits={};per={}
    for o in parts:
        hull=bvh(o);collisions={n:len(x.overlap(hull))for n,x in tests.items()}
        per[o.name]=collisions
        if any(collisions.values()):hits[o.name]={k:v for k,v in collisions.items()if v}
    print('舟岸实测',len(per),len(tests),hits,flush=True)
    m['泊位'].update(网格相交对数=per,碰撞=hits)
    return hits
def build(s,m):
    art=mats();deck(s,m,art);littoral(s,m,art)
    assert not contact(s,m)
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        build(s,m)
        persist(folder,k,s,m)
