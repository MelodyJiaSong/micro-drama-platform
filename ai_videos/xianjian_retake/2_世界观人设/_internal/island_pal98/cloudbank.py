"""阵南来路的崖脚与远树。相机沿桥实取，入口不再让平直的底板露在湖水线上。
三种阵态共用同一出芽、林色和岸脚。石像、转身点、机关、摆渡和俯视格位均不位移。"""
import os,sys,random,math,hashlib
sys.path.insert(0,os.path.dirname(__file__))
import bpy,numpy as np
from mathutils import Vector as V
from math import cos,sin,tau
from wicker import willow,coast,sky,upland,wash,objects
from littoral import getcol,unpack,title
from monsoonwoods import foliage,scan,finish
from banklight import airlight
from levels import load,persist,D
from fenlight import field,caress
from supports import surface
def ridge(s):
    # 透过高程与海岸距离控制远山，不在短坡内把一棵树拉长数倍。
    def ease(t):
        t=np.clip(t,0.,1.)
        return t*t*(3.-2.*t)
    ct=0
    for o in objects(s,'outside.mount'):
        if o.type!='MESH':continue
        if o.data.users>1:o.data=o.data.copy()
        mesh=o.data;n=len(mesh.vertices);ct+=n
        ps=np.empty((n,3),np.float32);mesh.vertices.foreach_get('co',ps.ravel())
        m=np.array(o.matrix_world);w=ps@m[:3,:3].T+m[:3,3]
        x,y,z=w.T.copy()
        west=ease((-x-68.5)/32.8)*ease((y+174.)/37.8)
        north=ease((-x-43.9)/19.)*ease((y+80.)/48.4)
        south=ease((-y-213.)/47.86)
        w[:,0]=x-8.73*west+1.07*north+2.61*south
        w[:,1]=y+10.63*north-10.73*south
        w[:,2]=-.326+(z+.326)*(1.-.109*west-.126*north-.165*south)
        back=np.array(o.matrix_world.inverted())
        mesh.vertices.foreach_set('co',np.ascontiguousarray(w@back[:3,:3].T+back[:3,3],np.float32).ravel())
        mesh.update()
    bpy.context.view_layer.update()
    return ct
def shore(s):
    """北端桥板两侧用入水散石和伏坡植物收口。止于山道肩外，树根取坳底实际交点。"""
    rng=random.Random(4824277)
    random.seed(28341);u=rng.uniform;pick=rng.choice
    col=getcol(s,'outside.mount');g=foliage('桥脚山樟')
    floor=next(o for o in s.objects if title(o)=='坳底'and o.get('part')in ('island.ravine','outside.approach'))
    floorcast=surface([floor])
    for mt in g.wood:scan(mt,'bark_brown_02',.751,.91,.728,.012)
    for mt in g.wood+g.tree:airlight(mt,14,81,.38)
    stones=[finish('山口水脚'+str(j),p,3.926,118,.0113,(.516,.782),(.81,.84,1.43),moss='526232',damp=True) for j,p in enumerate([
        ['0F1918','2B3530','57594C','898876'],['0F1313','263021','4F5741','868977'],['192420','374637','656B56','978F7A']])]
    for mt in stones:
        scan(mt,'mossy_rock',.793,.634,.527,.0184,(.687,.756,.583))
        airlight(mt,19,101,.452)
    c=grass=trees=0
    for side in (-1,1):
        for j in range(215):
            h=u(.123,.683)
            if j<29:
                a=1.227+j*.261
                h=min(a-1.084,u(.314,.691))
                y=-117.936+.496*sin(a*1.373+side)+u(-.261,.264)
                x=-33.67+side*a
            elif j<115:
                x=(-41.731 if side==-1 else -24.993)+u(-.491,.517)+.382*sin(j*.43)
                y=-117.814-(j-29)*.326
            else:
                x=-33.67+side*u(2.965,8.778)
                y=u(-128.531,-117.588)
            if abs(x+33.67)<1.18+h*1.15:continue
            z=u(-.32,-.13)if y>-118.26 or x< -41.693 or x>-25.09 else u(-.202,-.065)
            g.geo.rock(pick(stones),(x,y,z),(h*u(.83,1.362),h*u(.912,1.51),h*u(.516,1.19)),12,8,.258);c+=1
        for j in range(48):
            a=u(3.752,7.685);x=-33.67+side*a;y=u(-141.371,-118.547)
            point=floorcast.ray_cast((x,y,.45),(0,0,-1),.684)[0]
            if point is None:continue
            willow(g,x,y,point.z-.008,u(1.84,5.647));trees+=1
        for j in range(5042):
            x=-33.67+side*u(1.51,8.263);y=u(-138.213,-117.839)
            point=floorcast.ray_cast((x,y,.45),(0,0,-1),.684)[0]
            if point is None:continue
            z=point.z-.006
            for i in range(5):
                a=i*2.399+j*.681
                h=u(.084,.381)
                d=V((cos(a)*h,sin(a)*h,u(.065,.292)))
                w=V((-d.y,d.x,.027))*u(.082,.185)
                p=V((x,y,z));q=p+.488*d+V((0,0,.078))
                g.leaves.face(pick(g.tree),p,q+w,p+d,q-w)
            grass+=1
    unpack(g.geo,col,'outside.mount','山樟与水边乱石')
    unpack(g.leaves,col,'outside.mount','叶片 · 山樟下细芒')
    print('桥头林岸',c,trees,grass,flush=True)
    assert c>300 and trees>=32
    return dict(入水岩=c,樟树=trees,细芒=grass)
def grey(mt,shade,weight=.798,scale=5.51):
    if mt.get('阵中湿石'):return
    mt['阵中湿石']=True
    t=mt.node_tree;bs=next((a for a in t.nodes if a.type=='BSDF_PRINCIPLED'),None)
    if not bs:return
    def node(n,x,y):
        a=t.nodes.new('ShaderNode'+n)
        a.location=(bs.location.x+x,bs.location.y+y)
        return a
    c=bs.inputs['Base Color']
    xyz=node('NewGeometry',-1210,-1355)
    f=node('TexNoise',-966,-1355)
    f.inputs['Scale'].default_value=scale;f.inputs['Detail'].default_value=7.21
    f.inputs['Roughness'].default_value=.682
    t.links.new(xyz.outputs['Position'],f.inputs['Vector'])
    ramp=node('ValToRGB',-722,-1355);ramp.label='石材浸润层'
    ramp.color_ramp.elements[0].position=.354;ramp.color_ramp.elements[0].color=(*(v*.314 for v in shade),1.)
    ramp.color_ramp.elements[1].position=.692;ramp.color_ramp.elements[1].color=(*(v*1.588 for v in shade),1.)
    t.links.new(f.outputs['Fac'],ramp.inputs[0])
    a=node('MixRGB',-383,-1334);a.blend_type='MULTIPLY';a.inputs[0].default_value=weight
    if c.is_linked:t.links.new(c.links[0].from_socket,a.inputs[1])
    else:a.inputs[1].default_value=c.default_value
    t.links.new(ramp.outputs[0],a.inputs[2]);t.links.new(a.outputs[0],c)
    bs.inputs['Specular IOR Level'].default_value=.227
def finish_light(s):
    # 以实际可见物调石材，不改沉没、倾斜和机关脚位。
    for mt in bpy.data.materials:
        name=mt.name
        if not mt.use_nodes:continue
        if '水际观音'in name:grey(mt,(.375,.376,.337),.919,8.31)
        elif '濡石'in name:grey(mt,(.541,.61,.552),.862,4.31)
        elif '八角台露骨料'in name:grey(mt,(.687,.73,.681),.732,3.61)
        elif '守台龛石'in name:grey(mt,(.963,.954,.913),.843,6.137)
        elif '桩顶磨面'in name or '湿桩'in name:grey(mt,(.621,.668,.616),.82,5.81)
        elif '林湾浸岩'in name:
            grey(mt,(.581,.643,.52),.798)
            airlight(mt,17,117,.54)
        elif '砂土 · 潮沟'in name:grey(mt,(.57,.651,.438),.832,2.88)
        elif '山雨远翠'in name or '远岸烟岚'in name or '积翠 · 岩山'in name:
            grey(mt,(.608,.739,.661),.879,1.44)
            airlight(mt,27,139,.58)
        elif '潮蚀 ·'in name:airlight(mt,14,107,.525)
        if mt.get('空气色')and any(tag in name for tag in ('林湾浸岩','山雨远翠','远岸烟岚','积翠 · 岩山','隔溪林树','榉木远坡','潮蚀 ·','山间根木')):
            for a in mt.node_tree.nodes:
                if a.type=='EMISSION':
                    a.inputs[0].default_value=(.271,.374,.414,1.)
                    a.inputs[1].default_value=.517
    for light in s.objects:
        if light.type=='LIGHT'and light.name.startswith(('西岸折光','石刻侧光')):
            light.data.energy*=.829
    for n in s.world.node_tree.nodes:
        if n.type=='BACKGROUND'and abs(n.inputs['Strength'].default_value-.932)<.001:
            n.inputs['Strength'].default_value=.614
        if n.type=='MAP_RANGE'and abs(n.inputs[2].default_value-.346)<.001:
            n.inputs[2].default_value=.279;n.inputs[3].default_value=.422
    s.view_settings.exposure-=.103
def prepare(s,m,k):
    random.seed(823532);sky(s);coast(s)
    m['湿岸林色']=upland(s,willow,True)
    m['远景展宽顶点']=ridge(s)
    s.view_settings.exposure+=.19
    wash(s,m,k)
    m['南岸收口']=shore(s)
    finish_light(s)
    bpy.context.view_layer.update()
    m['水陆共景']=field(s)
    print('共景实测',m['水陆共景'],flush=True)
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        prepare(s,m,k)
        persist(folder,k,s,m)
