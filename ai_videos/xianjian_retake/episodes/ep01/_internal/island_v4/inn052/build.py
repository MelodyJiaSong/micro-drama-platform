"""静态空间参考，Blender 5.2 后台运行。时间线每个编号对应一个独立机位。"""
from pathlib import Path
import bpy,math,json,hashlib,sys
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
out=root/'views';out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
def collection(n):
    c=bpy.data.collections.new(n);s.collection.children.link(c);return c
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='余杭客栈 · 门内与院落'
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.display.render_aa='8';s.view_settings.view_transform='Standard'
q=s.display.shading;q.light='FLAT';q.color_type='OBJECT';q.show_cavity=False;q.show_shadows=False;q.show_specular_highlight=False
q.background_type='WORLD'
s.world=bpy.data.worlds.new('neutral');s.world.color=(1,1,1)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.frame_start=1;s.frame_end=28
meshes={}
for k,cmd,kw in [('box','cube',{}),('rod','cylinder',dict(vertices=48)),('ring','torus',dict(major_radius=.085,minor_radius=.014)),('orb','uv_sphere',dict(segments=24,ring_count=12))]:
    getattr(bpy.ops.mesh,'primitive_'+cmd+'_add')(**kw)
    ob=bpy.context.object;meshes[k]=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
def rgb(m):
    if isinstance(m,int):return (m/255,)*3
    return tuple(int(m[i:i+2],16)/255 for i in (0,2,4))
def obj(k,a,d,m,n=None):
    o=bpy.data.objects.new(n or k,meshes[k]);c.objects.link(o);o.location=a;o.scale=d
    o.color=tuple(((x+.055)/1.055)**2.4 for x in rgb(m))+(1,)
    return o
def box(a,d,m,n=None):return obj('box',a,[x/2 for x in d],m,n)
def rod(a,b,r,m,n=None):
    a,b=V(a),V(b);o=obj('rod',(a+b)/2,(r,r,(a-b).length/2),m,n)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def post(x,y,z,h,r,m,n=None):return rod((x,y,z),(x,y,z+h),r,m,n)
def orb(a,d,m):return obj('orb',a,d,m)
def block(x,y,z,w,d,h,m,n=None):return box((x,y,z+h/2),(w,d,h),m,n)
fixed=[]
def section(n):
    global c
    c=collection(n);fixed.append(c)
section('01 · 门槛与墙体')
block(0,-3.83,-.14,10.6,9,.14,245,'Hall')
block(0,.57,0,2.72,.15,.095,174,'T1')
block(0,.94,-.18,3.68,.58,.11,210,'Step')
block(0,6.6,-.38,17,12,.2,235,'Yard')
for sign,idx in [(1,1),(-1,2)]:
    x=1.5*sign
    block(x,0,0,.51,.51,.24,177,'Stone'+str(idx))
    post(x,0,.24,3.24,.225,122,'P'+str(idx))
    post(x,0,.235,.046,.24,141)
    block(1.39*sign,1.18,.0,.09,1.32,2.85,196,'D'+str(idx))
    for z in [.17,1.22,2.56]:block(1.342*sign,1.18,z,.022,1.32,.071,178)
    obj('ring',(sign*1.309,1.48,1.13),(1,1,1),86,'Ring'+str(idx)).rotation_euler.y=1.571
    block(3.485*sign,.38,0,3.68,.33,6.15,223)
    for a in [2.37,3.76]:
        block(sign*a,.19,.78,1.13,.12,1.86,247)
        for dx in [-.58,0,.58]:block(sign*(a+dx),.11,.78,.044,.06,1.86,184)
        for z in [.78,1.77,2.64]:block(sign*a,.11,z,1.2,.06,.045,177)
    block(3.5*sign,.17,0,3.6,.09,.77,206)
block(0,.27,2.84,10.6,.36,.22,155)
block(0,.32,3.06,3.42,.19,3.0,220)
for x in [-.85,0,.85]:block(x,.2,3.22,.71,.06,.64,245)
block(0,1.21,3.04,10.8,1.96,.19,159,'Eaves')
section('02 · 院落四界及地标')
block(.42,8.56,-.18,5.74,.32,2.65,220,'House')
for sign in (-1,1):
    o=box((.42,9.65+sign*1.0,2.89),(6.25,2.33,.2),158);o.rotation_euler.x=-sign*.46
    block(.42+sign*2.84,9.75,-.18,.14,2.5,2.72,214)
    block(.08+sign*.345,8.34,-.18,.66,.1,2.2,172)
    block(.08+sign*.345,8.26,.93,.53,.02,.89,192)
block(.08,8.28,2.02,1.58,.12,.11,159)
block(0,8.10,-.18,1.82,.61,.125,190)
for j in range(22):post(-3.19,1.64+j*.319,-.18,1.52,.091,205)
for z in [.4,1.16]:block(-3.1,5,z,.07,7,.07,179)
block(-4.96,8.61,-.18,5.02,.23,1.68,192)
block(4.9,5.7,-.18,.23,10.5,2.54,216,'Lane wall')
block(.2,12,-.18,10,.35,2.2,204)
for x in [.96,2.83]:post(x,6.9,-.18,1.92,.041,151)
rod((.78,6.90,1.69),(3,6.90,1.69),.036,152)
for x,col in [(1.46,161),(2.25,189)]:box((x,6.9,1.25),(.62,.06,.88),col)
post(2.24,4.32,-.18,.68,.69,183,'W1')
post(2.24,4.32,.44,.102,.74,152)
post(2.24,4.32,.54,.01,.52,118)
rod((-2.43,4,-.18),(-2.16,4,3.25),.16,167,'Willow')
for j in range(5):
    orb((-2.65+j*.43,4.2,3.17+math.cos(j)*.31),(.75,.73,.84),201)
for j in range(7):
    x=-2.18+j*.25;h=1.0+.33*math.sin(5*j)
    rod((x,4,3),(x-.14,4,3-h),.044,206)
section('03 · 大堂与柜台')
block(0,-8.25,0,10.55,.24,6.22,218)
block(0,-3.89,6.1,10.65,8.8,.24,212)
for sign in (-1,1):
    block(5.23*sign,-3.88,0,.24,8.7,6.15,222)
    for j in range(4):
        y=-.9-j*1.96
        for h in [.76,3.72]:
            block(sign*5.085,y,h,.1,1.36,1.66,250)
            for dy in [-.7,0,.7]:block(sign*5.02,y+dy,h,.08,.052,1.68,164)
            for z in [h,h+.86,h+1.64]:block(sign*5.02,y,z,.08,1.44,.054,170)
for x in [-3.46,-1.8,0,1.8,3.46]:
    for z in [.02,3.27]:
        block(x,-8.055,z,1.29,.08,2.42,183)
        block(x,-8.002,z+.92,1.05,.04,1.24,244)
        for dx in [-.31,0,.31]:block(x+dx,-7.97,z+.92,.038,.03,1.24,194)
        block(x,-7.97,z+1.51,1.1,.03,.048,194)
block(3.05,-2.16,0,1.06,3.78,.89,188,'Counter')
block(3.05,-2.16,.89,1.21,3.91,.089,145)
for z in [1.02,1.63,2.24]:block(4.7,-2.11,z,.65,3.53,.085,174)
for y in [-1.21,-1.89,-2.48]:
    post(4.52,y,1.105,.36,.19,147)
    post(4.52,y,1.465,.11,.139,158)
for x,y in [(-3.36,-1.92),(-2.41,-4.39),(1.05,-4.63)]:
    block(x,y,.77,1.4,.9,.09,168)
    for dx in [-.57,.57]:
        for dy in [-.34,.34]:block(x+dx,y+dy,0,.087,.087,.77,151)
    for dy in [-.72,.72]:
        block(x,y+dy,.41,1.18,.29,.08,170)
        for dx in [-.46,.46]:block(x+dx,y+dy,0,.08,.2,.41,161)
section('04 · 楼梯与二层回廊')
def rail(a,b,total):
    a,b=V(a),V(b);v=V((0,0,.83))
    rod(a+v,b+v,.052,132)
    for j in range(total+1):
        u=a.lerp(b,j/total);rod(u,u+v,.032,152)
for sign in [-1,1]:
    block(sign*4.39,-3.78,2.88,1.52,8.35,.23,158)
    rail((sign*3.7,.2,3.1),(sign*3.7,-7.72,3.1),16)
    for y in [-1.25,-4.12,-7.1]:post(sign*3.7,y,0,6,.12,150)
block(0,-7.58,2.88,7.31,1.07,.23,158)
rail((-3.63,-7.08,3.11),(3.63,-7.08,3.11),17)
block(2.85,-6.48,2.88,1.58,1.16,.23,153)
for j in range(17):block(-2.61+j*.284,-6.42,.183*j,.285,1.04,.185,160 if j%2 else 178)
rail((-2.75,-5.94,0),(2.06,-5.94,3.11),17)
rail((2.06,-5.94,3.11),(3.7,-5.94,3.11),4)
for y in [-1.31,-4.14,-7.16]:block(0,y,5.62,10.4,.24,.43,167)
# 可复查的平面坐标和地标
prior=json.loads((root.parent/'inn051/coordinates.json').read_bytes())
for name,xy in prior['fixed'].items():
    live=bpy.data.objects[name.split(' ')[0]]
    assert (V(xy)-live.location.xy).length<.001
cams=[
# 室内 x,y,z   ·   看向 x,y,z   ·   全画幅焦距
(2.32,-3.28,1.12, 1.03,0,.57,48),
(-1.24,-5.28,1.65, .14,-.5,1,32),
(.6,-3.05,.57, .15,0,.46,39),
(.97,-3.95,1.32, .01,-.1,.96,36),
(2.32,-3.75,1.16, 1.15,0,.645,56),
(1.85,-2.92,.78,1.16,0,.61,43),
(-1.48,-4.71,1.63,.03,-.17,1,33),
(1.52,-4.18,1.45,-.22,-.2,1.04,38),
(.05,-4.75,1.58,.03,-.2,.98,36),
(2.03,-3.45,.97,.89,0,.61,46),
(1.07,-3.81,1.4,-.29,-.41,1.08,32),
(-.85,-5.9,1.88,-.18,-.75,.98,31),
(1.57,-4.97,1.43,.12,-.32,1,35),
(-1.36,-4.09,1.38,.23,-.15,.81,38),
(1.14,-3.77,1.03,.46,-.17,.74,43),
(1.76,-3.13,1.04,.83,-.08,.72,42),
(1.19,-3.28,.89,.46,-.19,.76,44),
(.15,-3.62,.96,.18,-.2,.68,40),
(1.98,-3.41,.93,.84,-.08,.73,44),
(.81,-4.04,1.29,.11,-.21,.78,39),
(2.16,-3.39,.91,1.14,-.03,.65,53),
(.8,-3.84,1.25,.03,-.24,.73,37),
(2.09,-3.28,1.03,1.14,-.02,.65,51),
(.6,-3.86,1.21,.17,-.17,.77,41),
(.53,-4.94,1.46,.07,-.32,.99,39),
(-.45,-4.61,1.49,.11,.34,1.02,34),
(-.15,-2.52,1.84,.08,2.12,1.06,33),
(-.27,2.26,1.48,.17,-1.15,1.32,19)]
def unit(n,x,y,z,h,r,color,slope=0):
    # 只有占位体，无骨骼、关节、服装、五官或动作线。
    verts=[];faces=[]
    sections=[(0,.81),(.05,.97),(.14,1),(.76,1),(.88,.94),(.968,.62),(1,.29)]
    for t,w in sections:
        for j in range(32):
            ang=2*math.pi*j/32
            verts.append((min(t/.76,1)*slope+r*w*math.cos(ang),r*w*.9*math.sin(ang),t*h))
    for i in range(len(sections)-1):
        for j in range(32):
            a=i*32+j;b=i*32+(j+1)%32
            faces.append((a,b,b+32,a+32))
    faces+=[list(reversed(range(32))),list(range(len(verts)-32,len(verts)))]
    m=bpy.data.meshes.new(n);m.from_pydata(verts,[],faces);m.update()
    o=bpy.data.objects.new(n,m);c.objects.link(o);o.location=(x,y,z)
    o.color=tuple(((v+.055)/1.055)**2.4 for v in rgb(color))+(1,)
    return o
# 每项仅记录本镜事件；未改动状态从上一镜继承。
stage={'young':[-1.58,-1.58,0,1.74],'elder':[.895,0,0,1.04],'support':'P1','pot':None,'holder':None}
changes={2:'逍遥走近',3:'停步',7:'逍遥退回堂内',12:'客房段后带壶回来',13:'循声走近',14:'逍遥靠近蹲下',15:'壶从逍遥转给酒剑仙',16:'酒剑仙饮尽',17:'壶交还逍遥',18:'逍遥试倒',20:'放下空壶',25:'逍遥先起，酒剑仙起身离柱',26:'酒剑仙跨槛出画',27:'逍遥追到门口'}
import copy
rows=[];sets=[]
for i,(key,ref) in enumerate(prior['shots'].items(),1):
    c=collection(f'{i:02d} · {key}');start=copy.deepcopy(stage)
    if i in (2,3,7,12,13,14,25,26,27):
        stage['young']=ref['young']+[0,1.14 if i==14 else 1.74]
    if i==25:stage.update(elder=[.724,0,0,1.77],support='free')
    if i==26:stage['elder']=[.69,1.04,-.07,1.77]
    if 12<=i<=14 or i==18:stage.update(pot=ref['pot']+[{12:1.18,13:1.12,14:.76,18:.77}[i]],holder='c1')
    if i in (15,17):stage.update(pot=[.31,-.21,.735 if i==15 else .65],holder='both')
    if i==16:stage.update(pot=[.72,-.14,.985],holder='c6')
    if i==20:stage.update(pot=[-.94,-.29,0.123],holder='floor')
    moment=copy.deepcopy(stage)
    if i==15:stage.update(pot=[.62,-.21,.74],holder='c6')
    if i==17:stage.update(pot=[.09,-.37,.69],holder='c1')
    if i==26:stage['elder']=None
    if i not in changes:assert stage==start==moment
    subjects={}
    short=key+'.'
    subjects['c1']=unit(short+'c1',*moment['young'],.238,'537FB4')
    if moment['elder']:
        subjects['c6']=unit(short+'c6',*moment['elder'],.225,'348B6A',.155 if i<25 else 0)
    if moment['pot']:
        x,y,z=moment['pot']
        subjects['pot']=obj('orb',(x,y,z),(.112,.112,.123),'C28A37',short+'pot')
        post(x,y,z+.06,.132,.045,'C28A37',short+'mouth')
    cx,cy,cz,tx,ty,tz,lens=cams[i-1]
    cam=bpy.data.objects.new('CAM.'+key,bpy.data.cameras.new(key));c.objects.link(cam)
    cam.location=(cx,cy,cz);cam.rotation_euler=(V((tx,ty,tz))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;cam.data.sensor_width=36
    s.timeline_markers.new(key,frame=i).camera=cam
    for ob in subjects.values():ob['shot']=key
    for ob in c.objects:
        if ob.type!='MESH':continue
        for fr,hidden in [(0,True),(i,False),(i+1,True)]:
            ob.hide_render=ob.hide_viewport=hidden
            for prop in ('hide_render','hide_viewport'):ob.keyframe_insert(data_path=prop,frame=fr)
    row=dict(shot=key,index=i,enter=start,view=moment,exit=copy.deepcopy(stage),event=changes.get(i,''),camera=cam.name,
             eye=[cx,cy,cz],target=[tx,ty,tz],lens=lens,axis='院外向内' if i==28 else '堂内向外')
    rows.append(row);sets.append((cam,subjects))
def fingerprint():
    return hashlib.sha256(repr([(ob.name,tuple(ob.matrix_world),tuple(ob.color)) for group in fixed for ob in group.objects]).encode()).hexdigest()
def focus(i):
    s.frame_set(i);s.camera=sets[i-1][0];bpy.context.view_layer.update()
focus(1)
stamp=fingerprint()
s['使用说明']='时间线 1–28 逐帧切换机位。仅静态参考，标记切换相机。蓝=逍遥，绿=酒剑仙，赭=酒壶。'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA'
            sp.overlay.show_overlays=False;sp.shading.light='FLAT';sp.shading.color_type='OBJECT'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'inn.blend'))
for i,(cam,subs) in enumerate(sets,1):
    focus(i);row=rows[i-1];assert fingerprint()==stamp and s.camera==cam
    def project(pt):
        u,v,z=world_to_camera_view(s,cam,V(pt))
        return [round(u*960,2),round((1-v)*540,2),round(z,3)]
    def center(o):
        return o.matrix_world @ (sum((V(x) for x in o.bound_box),V((0,0,0)))/8)
    row['fixed']=stamp
    row['screen']={k:project(center(o)) for k,o in subs.items()}
    row['screen'].update({k:project((*bpy.data.objects[k].location.xy,.62)) for k in ['P1','P2','D1','D2','W1','Counter']})
    assert len([o for col in bpy.data.collections if col.name[:2].isdigit() and ' · s' in col.name for o in col.objects if o.type=='MESH' and not o.hide_render])==len(subs)+int('pot' in subs)
    if i<25:
        pts=[subs['c6'].matrix_world@v.co for v in subs['c6'].data.vertices]
        p=bpy.data.objects['P1']
        gap=min((v.xy-p.location.xy).length-p.scale.x for v in pts if v.z>.24)
        row['gap_m']=round(gap,6)
        assert abs(gap)<.0001 and abs(min(v.z for v in pts))<.0001 and min(v.y for v in pts)>-.3
        assert max(v.y for v in pts)<.52
        row['contactPx']=project((1.275,0,.79))
        assert row['screen']['c1'][0]<row['screen']['c6'][0]<row['screen']['P1'][0]
    elif i in (25,26):
        assert (subs['c6'].location.xy-bpy.data.objects['P1'].location.xy).length>.46
    if i==28:assert row['screen']['P1'][0]<row['screen']['P2'][0] and row['screen']['Counter'][0]<480
    path=out/(row['shot']+'.png');s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    row['imageSha256']=sha(path)
save(root/'calibration.json',dict(layoutSha256=sha(root/'inn.blend'),anchors={o.name:list(o.location) for g in fixed for o in g.objects if o.name in ('P1','P2','Stone1','Stone2','T1','D1','D2','Ring1','Ring2','W1','Willow','House','Counter')},geometry=stamp,shots=rows))
print('verified',len(rows),stamp)

