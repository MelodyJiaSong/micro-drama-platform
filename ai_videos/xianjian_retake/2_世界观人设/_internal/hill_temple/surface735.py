"""山径第 4 栏。独立开 m09，在对应的泥迹区域减少连片反光。草本按真实叶片参数化。
不改摄影机、地表、根部、顶点或其他对象；同一材质在两个时段均有效。
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from botanical_repair import *
from finish import linear
from press import render

class Layer:
    def __init__(self,mat):
        self.tree=mat.node_tree
        self.bs=next(n for n in self.tree.nodes if n.type=='BSDF_PRINCIPLED')
        self.plug=self.tree.links.new
    def make(self,typ,x,y,lab=''):
        n=self.tree.nodes.new('ShaderNode'+typ)
        n.location=x,y
        if lab:n.label=lab
        return n
    def set(self,i,x):
        if type(x)in (float,int,tuple):i.default_value=x
        else:self.plug(x,i)
    def calc(self,op,a,b,x,y):
        n=self.make('Math',x,y)
        n.operation=op
        self.set(n.inputs[0],a);self.set(n.inputs[1],b)
        return n.outputs[0]
    def map(self,f,lo,hi,a,b,x,y,name=''):
        n=self.make('MapRange',x,y,name)
        n.interpolation_type='SMOOTHERSTEP'
        self.plug(f,n.inputs[0])
        for i,value in enumerate((lo,hi,a,b),1):n.inputs[i].default_value=value
        return n.outputs[0]
    def mix(self,a,b,f,x,y,op='MIX',name=''):
        n=self.make('MixRGB',x,y,name);n.blend_type=op
        for i,c in enumerate((f,a,b)):self.set(n.inputs[i],c)
        return n.outputs[0]
    def noise(self,p,scale,detail,x,y,label):
        n=self.make('TexNoise',x,y,label);n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.671
        self.plug(p,n.inputs['Vector'])
        return n.outputs[0]
    def ramp(self,f,pairs,x,y,label):
        n=self.make('ValToRGB',x,y,label);r=n.color_ramp
        r.elements.remove(r.elements[1])
        for i,(u,c) in enumerate(pairs):
            e=r.elements.new(u) if i else r.elements[0]
            e.position=u;e.color=linear(c) if type(c)==str else (*c,1)
        self.plug(f,n.inputs[0]);return n.outputs[0]
def mud(strength):
    t=Layer(bpy.data.materials['泥路与高草']);b=t.bs.inputs
    old=b['Base Color'].links[0].from_socket
    rough=b['Roughness'].links[0].from_socket
    att=t.make('Attribute',-1040,2740,'实测路面');att.attribute_name='泥迹'
    mask=att.outputs['Fac']
    p=t.make('NewGeometry',-1330,3360).outputs['Position']
    a=t.noise(p,1.53,5.1,-1070,3370,'浅洼 · 米')
    grit=t.noise(p,24.9,3.6,-1070,3110,'砾石干湿边')
    f=t.mix(a,grit,.262,-843,3240)
    water=t.map(f,.563,.646,0.,1.,-585,3440,'零星水泽')
    wet=t.calc('MULTIPLY',water,mask,-320,3420)
    dry=t.calc('SUBTRACT',mask,wet,-320,3210)
    tint=t.ramp(f,[(.29,(.88,.81,.79)),(.49,(.59,.53,.48)),(.63,(.25,.225,.191))],-625,3000,'泥团遇水吸光')
    tint=t.mix(tint,(strength,strength,strength,1.),1.,-282,2890,'MULTIPLY')
    t.plug(t.mix(old,tint,mask,7,2740,'MULTIPLY','仅按泥迹混合'),b['Base Color'])
    # 土粒的表面仍使用原实测粗糙度纹理。水膜仅在零星的浅洼连成。
    r=t.calc('MULTIPLY',dry,.226,-61,3800)
    r=t.calc('ADD',r,rough,138,3770)
    r=t.calc('SUBTRACT',r,t.calc('MULTIPLY',wet,.134,-41,3550),367,3680)
    t.plug(t.calc('MINIMUM',r,.953,584,3660),b['Roughness'])
    t.plug(t.map(dry,.0,.996,.473,.058,166,3170,'石粒留光、泥面散射'),b['Specular IOR Level'])
    t.plug(t.calc('MULTIPLY',wet,.24,395,2950),b['Coat Weight'])
    b['Coat Roughness'].default_value=.335
    t.plug(b['Normal'].links[0].from_socket,b['Coat Normal'])
def lamina(obj,name):
    flower=name in ('药紫','朱叶')
    cnt=9 if flower else 11
    m=obj.data
    assert len(m.vertices)%(cnt*3)==0 and m.users==1
    # 三列是左右叶缘和中脉。属性在三角面内插值，避免相邻花叶的纹路连成一片。
    v=m.attributes.new('叶片局部','FLOAT_VECTOR','POINT')
    r=random.Random(len(m.vertices))
    for i in range(0,len(m.vertices),cnt*3):
        seed=r.uniform(.05,.95)
        for j in range(cnt*3):v.data[i+j].vector=(.5*(j%3),int(j/3)/(cnt-1),seed)
    src=obj.active_material
    assert src.name==name
    if flower:
        # 红苞和紫花是本场特有材质。其余叶材与树林共用，单独分出药草用材。
        assert not [o for o in bpy.data.objects if o.type=='MESH'and o!=obj and o.active_material==src]
        material=src
    else:
        material=src.copy()
        material.name=name+' · '+obj.name.split(' · ')[0]+'叶脉'
        obj.active_material=material
    t=Layer(material);b=t.bs.inputs
    a=t.make('Attribute',-1710,2400,'叶缘至中脉 · 叶基至叶尖 · 株间变化')
    a.attribute_name='叶片局部'
    coord=a.outputs['Vector']
    split=t.make('SeparateXYZ',-1460,2580);t.plug(coord,split.inputs[0])
    x,y,z=split.outputs
    scale=t.make('VectorMath',-1430,2320);scale.operation='MULTIPLY'
    t.plug(coord,scale.inputs[0]);scale.inputs[1].default_value=(6.4,1.,3.)
    strand=t.noise(scale.outputs[0],3.73 if flower else 6.331,2.6,-1160,2260,'顺生纤维')
    slope=t.calc('SUBTRACT',x,.5,-1250,2850)
    dist=t.calc('ABSOLUTE',slope,0,-1047,2850)
    center=t.map(dist,.0,.036,1.,0.,-806,3000,'主脉')
    left=t.calc('MULTIPLY',dist,.358,-830,2630)
    branches=t.calc('SUBTRACT',y,left,-608,2630)
    branches=t.calc('MULTIPLY',branches,52.8 if not flower else 21.7,-393,2660)
    branches=t.calc('SINE',branches,0.,-172,2650)
    veins=t.map(branches,.901,.999,0.,.44 if not flower else .105,48,2660,'斜向侧脉')
    vein=t.calc('MAXIMUM',center,veins,315,2810)
    base={
       '朱叶':['60142a','b0272a','eb6245','f7ad72'],
       '药紫':['562874','8155a2','c59bd8','f4d9eb'],
       '黄绿叶':['294014','577431','9bb653','c1ce76'],
       '青冈叶':['172e12','335623','669138','abb96c']
    }[name]
    u=t.mix(y,z,.224,-909,1830)
    u=t.mix(u,strand,.452,-661,1850)
    color=t.ramp(u,list(zip([.168,.38,.62,.853],base)),-398,1830,'叶基和外缘色斑')
    fib=t.ramp(strand,[(.33,(.51,.49,.449)),(.66,(1.21,1.12,1.04))],-405,2170,'透光薄隙')
    color=t.mix(color,fib,.71,-69,1862,'MULTIPLY')
    intensity=t.calc('MULTIPLY',vein,.397 if flower else .529,523,2790)
    color=t.mix(color,linear(base[-1]),intensity,166,1838)
    t.plug(color,b['Base Color'])
    t.plug(t.map(strand,.27,.736,.573,.343,143,1517,'表皮反光'),b['Roughness'])
    bump=t.make('Bump',817,2392,'叶脊与纵纹 · 亚毫米')
    bump.inputs['Strength'].default_value=.39
    bump.inputs['Distance'].default_value=.000119 if flower else .000253
    t.plug(t.mix(strand,vein,.41,510,2266),bump.inputs['Height'])
    t.plug(bump.outputs[0],b['Normal'])
    tr=next((n for n in t.tree.nodes if n.type=='BSDF_TRANSLUCENT'),None)
    if not tr:
        dst=next(n for n in t.tree.nodes if n.type=='OUTPUT_MATERIAL')
        shader=dst.inputs[0].links[0].from_socket
        tr=t.make('BsdfTranslucent',825,685,'花瓣薄层')
        mix=t.make('MixShader',1120,418)
        mix.inputs[0].default_value=.214
        t.plug(shader,mix.inputs[1]);t.plug(tr.outputs[0],mix.inputs[2]);t.plug(mix.outputs[0],dst.inputs[0])
        dst.location=(1400,372)
    t.plug(color,tr.inputs['Color'])
    t.plug(bump.outputs[0],tr.inputs['Normal'])
    return dict(blades=len(m.vertices)//(cnt*3),material=material.name,attribute=v.name,triangles=len(m.polygons)*2)
def valley(s):
    # 整片山谷共用高程水汽。远林保留真实几何和冠层落影，坡脚处有薄的横向雾带。
    t=Layer(bpy.data.materials['雾岚深林'])
    pos=t.make('NewGeometry',-1445,1960).outputs['Position']
    axis=t.make('VectorMath',-1220,1960);axis.operation='MULTIPLY'
    t.plug(pos,axis.inputs[0]);axis.inputs[1].default_value=(.037,.036,.145)
    bands=t.noise(axis.outputs[0],1.,5.43,-968,1970,'山风与谷雾')
    high=t.noise(pos,1.08,4.72,-982,1550,'林梢')
    strata=t.ramp(bands,[(.318,(.286,.331,.359)),(.515,(.649,.715,.751)),(.629,(1.132,1.17,1.212))],-655,1936,'谷岚疏密')
    leaf=t.ramp(high,[(.34,(.615,.7,.711)),(.62,(1.134,1.162,1.102))],-654,1612,'松针微光')
    b=t.bs.inputs
    t.plug(t.mix(t.mix(b['Base Color'].links[0].from_socket,leaf,.93,-198,1598,'MULTIPLY'),strata,.47,164,1487,'MULTIPLY'),b['Base Color'])
    for n in list(t.tree.nodes):
        if n.label=='山谷散射':
            t.plug(t.mix(strata,leaf,.242,814,-1026),n.inputs['Strength'])
    prev=b['Emission Strength'].links[0].from_socket
    t.plug(t.mix(prev,strata,.83,157,1841,'MULTIPLY'),b['Emission Strength'])
    # 林冠小面反光由松针簇的细法线控制，削弱切面感。
    b['Specular IOR Level'].default_value=.142
    # 世界着色在原有银月的物理方向上加一层按云厚衰减的月晕。晨光帧归零。
    tree=s.world.node_tree
    t.tree=tree;t.plug=tree.links.new
    bg=next(n for n in tree.nodes if n.type=='BACKGROUND')
    dot=next(n for n in tree.nodes if n.type=='VECT_MATH'and n.operation=='DOT_PRODUCT')
    ray=dot.outputs['Value']
    cloud=next(n for n in tree.nodes if n.type=='TEX_NOISE').outputs[0]
    halo=t.map(ray,.981,.9998,.0,.045,-83,-1420,'月外云散')
    glow=t.map(ray,.99889,1.,0.,.113,-84,-1760,'月边薄光')
    opacity=t.map(cloud,.25,.67,1.16,.306,155,-1399,'云翳')
    p=t.calc('ADD',halo,glow,171,-1760)
    effect=t.calc('MULTIPLY',opacity,p,442,-1510)
    blend=t.make('MixRGB',892,-615,'月晕 · 仅三更');blend.blend_type='ADD'
    t.plug(bg.inputs[0].links[0].from_socket,blend.inputs[1])
    t.plug(t.mix(effect,(.604,.822,1.,1.),1.,712,-1229,'MULTIPLY'),blend.inputs[2])
    for frame,v in [(48,1.),(49,0.)]:
        blend.inputs[0].default_value=v
        blend.inputs[0].keyframe_insert(data_path='default_value',frame=frame)
    t.plug(blend.outputs[0],bg.inputs[0]);bg.location.x=1267
    next(n for n in tree.nodes if n.type=='OUTPUT_WORLD').location.x=1510
    s.frame_set(1)
    assert blend.inputs[0].default_value==1
def process():
    trial,fac,look,*todo=sys.argv[sys.argv.index('--')+1:]
    assert trial.isascii() and trial.isalnum()
    root=WORK/'moist735'/trial
    root.mkdir(exist_ok=False,parents=True)
    src=HERE/'m09/hill.blend'
    assert hashfile(src)=='53b493719eb48dd43d22f6befe9e97d41c5b9f721a802ba0f7fb4b4bd0725505'
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    assert s.frame_current==1
    log=dict(source=hashfile(src),script=hashfile(Path(__file__)),density=float(fac),lamina={},plants={})
    s.view_settings.look={'base':'AgX - Base Contrast','keep':s.view_settings.look,'crisp':'AgX - Medium High Contrast'}[look]
    log['look']=s.view_settings.look
    mud(float(fac))
    valley(s)
    for plant in ('止血草','龙涎草'):
        objects=parts(plant)
        for k,o in objects.items():
            if k in ('药紫','朱叶','黄绿叶','青冈叶'):log['lamina'][o.name]=lamina(o,k)
        data=measure(plant,objects)
        assert data==load(HERE/'m09/plants.json')['plants'][plant]['after']
        log['plants'][plant]=data
    assert len(log['lamina'])==6
    log['materials']=sorted({x.material.name for x in s.objects for x in x.material_slots if x.material})
    assert set(load(HERE/'m09/hill_layout.json')['hill']['materials'])<=set(log['materials'])
    log['cam']={o.name:o['曝光'] for o in s.objects if o.type=='CAMERA'}
    assert s.camera.name=='hill_front' and s.frame_current==1
    assert not [a for a in bpy.data.images if a.source=='FILE' and a.users and not a.packed_file]
    out=root/'hill.blend'
    if 'save' in todo:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
        log['project']=hashfile(out)
        todo.remove('save')
    dump(root/'surface.json',log)
    if todo:
        render(s,root,todo,1024,16)
if __name__=='__main__':process()
