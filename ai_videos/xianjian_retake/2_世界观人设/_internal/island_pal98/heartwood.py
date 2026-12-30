"""原桩与衣料不改几何。枯木端面加芯裂和同心年轮，留出正、反、侧辨认两桩的夹角。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from fabric import *
def heart(o,center):
    x,y,h,r=center
    wood=finish('断面年轮'+o.name,['291609','735131','AA8561','D4C191'],5.561,217,.0017,(.452,.729),(1.31,.881,1.51))
    nodes=wood.node_tree.nodes;link=wood.node_tree.links.new
    xyz=next(n for n in nodes if n.type=='NEW_GEOMETRY')
    mat=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    def add(k,t,u,v):
        q=nodes.new('ShaderNode'+k);q.location=(u,v);q.label=t;return q
    local=add('VectorMath','偏心木髓',-1386,1260);local.operation='SUBTRACT'
    local.inputs[1].default_value=(x+.021,y-.033,h)
    link(xyz.outputs['Position'],local.inputs[0])
    axis=add('VectorMath','年轮长径',-1192,1267);axis.operation='MULTIPLY'
    axis.inputs[1].default_value=(1/r,.894/r,0)
    link(local.outputs[0],axis.inputs[0])
    rings=add('TexWave','断木的年轮',-1004,1318)
    rings.wave_type='RINGS';rings.rings_direction='Z'
    rings.inputs['Scale'].default_value=8.05
    rings.inputs['Distortion'].default_value=4.77
    rings.inputs['Detail'].default_value=4.39
    rings.inputs['Detail Scale'].default_value=1.21
    rings.inputs['Detail Roughness'].default_value=.697
    link(axis.outputs[0],rings.inputs[0])
    g=add('ValToRGB','心材的深浅',-747,1310)
    ae=g.color_ramp.elements
    ae[0].position=.015;ae[0].color=(.052,.022,.006,1)
    ae[1].position=.282;ae[1].color=(.826,.666,.438,1)
    link(rings.outputs['Fac'],g.inputs[0])
    mc=add('MixRGB','叠合纹理',-408,1383);mc.blend_type='MULTIPLY';mc.inputs[0].default_value=.392
    link(mat.inputs['Base Color'].links[0].from_socket,mc.inputs[1]);link(g.outputs[0],mc.inputs[2])
    link(mc.outputs[0],mat.inputs['Base Color'])
    bm=add('Bump','春材凹痕',-178,1443);bm.inputs['Distance'].default_value=.000563;bm.inputs['Strength'].default_value=.418
    link(g.outputs[0],bm.inputs['Height']);link(mat.inputs['Normal'].links[0].from_socket,bm.inputs['Normal'])
    link(bm.outputs[0],mat.inputs['Normal']);put(o,wood)
def threads(o,i):
    mat=o.active_material
    bs=next(q for q in mat.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
    bs.inputs['Sheen Weight'].default_value=.311 if i else .231
    bs.inputs['Sheen Roughness'].default_value=.426
    if 'Subsurface Weight'in bs.inputs:
        bs.inputs['Subsurface Weight'].default_value=.066
        bs.inputs['Subsurface Scale'].default_value=.0012
    cloth=mat.copy();cloth.name=mat.name+' · 缎边'
    bs=next(q for q in cloth.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
    bs.inputs['Sheen Weight'].default_value=.561
    idx=len(o.data.materials);o.data.materials.append(cloth)
    a,b=(30,301)if i else (119,321);t=a*b
    assert 2*t==len(o.data.vertices)
    for f in o.data.polygons:
        vid=f.vertices[0]%t;row=vid//a;col=vid%a
        if row in (1,3,b-5,b-3)or col in (1,a-3):f.material_index=idx
def new(s,m,k):
    cnt=0
    for ob in objects(s,'forest.stump'):
        if title(ob)!='不平断面':continue
        chosen=min(m['实桩'],key=lambda a:abs(a[1]-centre(ob).y))
        heart(ob,chosen);cnt+=1
    assert cnt>=2,cnt
    for i,o in enumerate(sorted(objects(s,'forest.robe'),key=lambda o:'靛'in o.name)):threads(o,i)
    for p in (['willow_','robe_willow_']if k=='island_robe'else['willow_']):
        camera(s,m,p+'reverse',(7.911,-66.884,1.592),(4.498,-68.552,.703),30.1)
        camera(s,m,p+'side',(2.351,-69.807,1.272),(4.682,-68.672,.664),29.52)
        camera(s,m,p+'plan',(4.76,-68.59,57),(4.76,-68.59,0),32,10.481)
        o=s.objects[p+'plan'];o.data.clip_start=54.76
        m['cameras'][p+'plan']['near']=o.data.clip_start
    s['俯视说明']='桩区正投影按离地 2.24 米剖视，以免头顶树冠掩盖互动地标。树木仍在原处。'
    area(s,getcol(s,'forest.stump'),'桩上漏光',(5.721,-69.941,4.381),(4.415,-68.68,.34),(3.77,4.53),418,(1,.931,.842))
    bpy.context.view_layer.update()
    m['搭衣量测']=prove(s,m)
    m['独立端面']=cnt
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k);new(s,m,k)
        persist(folder,k,s,m)
