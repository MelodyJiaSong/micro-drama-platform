"""场景 18 和 19。以同一套足点、叶路和伏桩制作三种可切换状态。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from waterstone import *
from supports import gap
from math import sin,cos,pi,tau
import where
import random
from collections import Counter
def mosaic(m,idx):
    # 砾石是嵌入台心的露骨料。倒角与足点仍以真实几何为准。
    T=m.node_tree;nodes=T.nodes;link=T.links.new
    base=next(q for q in nodes if q.type=='BSDF_PRINCIPLED')
    coord=next(q for q in nodes if q.type=='NEW_GEOMETRY')
    def node(t,p,n):
        q=nodes.new('ShaderNode'+t);q.location=p;q.label=n;return q
    cells=node('TexVoronoi',(-794,1339),'嵌石轮廓')
    cells.voronoi_dimensions='3D';cells.feature='DISTANCE_TO_EDGE'
    cells.inputs['Scale'].default_value=29+idx*3.8
    link(coord.outputs['Position'],cells.inputs['Vector'])
    d=node('ValToRGB',(-528,1314),'石粒边缘')
    link(cells.outputs['Distance'],d.inputs[0])
    d.color_ramp.elements[0].position=.003;d.color_ramp.elements[0].color=(.018,.016,.012,1)
    d.color_ramp.elements[1].position=.088;d.color_ramp.elements[1].color=(.92,.87,.777,1)
    bump=node('Bump',(-180,1548),'两毫米嵌隙')
    bump.inputs['Distance'].default_value=.0024;bump.inputs['Strength'].default_value=.582
    link(d.outputs[0],bump.inputs['Height'])
    link(base.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],base.inputs['Normal'])
    mult=node('MixRGB',(-148,1218),'砾心阴影');mult.blend_type='MULTIPLY'
    mult.inputs[0].default_value=.632
    link(base.inputs['Base Color'].links[0].from_socket,mult.inputs[1]);link(d.outputs[0],mult.inputs[2])
    link(mult.outputs[0],base.inputs['Base Color'])
    return m
def stones(s):
    coat=[]
    for i,t in enumerate([['232623','59554C','A9A28D','CEC3B7'],['161F1C','3D433E','757366','A99E81'],['181C1E','485050','858779','C4BDAB'],['171D19','383B2E','757359','AFA286']]):
        a=finish('湿桩'+str(i),t,3.31,239,.00216,(.338,.687),(1.32,1.07,1.86),moss='52602C',damp=True)
        coat.append(a)
    wear=finish('桩顶磨面',['27241F','655D52','A49E8B','DED5BB'],6.449,162,.00258,(.368,.675),(1.07,1.19,.647),moss='4C532F',damp=True)
    levels=[mosaic(finish('八角台露骨料'+str(i),t,6.9,153,.00231,(.354,.704),(1.19,1.07,1.84),moss='445229',damp=True),i)for i,t in enumerate([['2E2A24','63594B','9D9078','BDB7A1'],['252411','4C4841','827960','B2B39A']])]
    obsidian=[finish('守台龛石'+str(i),t,3.55,192,.00201,(.413,.737),(1.26,1.33,.881),moss='515932',damp=False)for i,t in enumerate([
        ['272821','555147','8F897B','C6C2AD'],['25231F','645C51','9D8E72','CCBEA8'],['212220','42433B','646657','948772'],['171817','252621','48493B','736B5E'],['222621','4C4B41','7F7E6E','ACA18E']])]
    r=random.Random(27048);parts=Counter()
    for o in s.objects:
        if o.type!='MESH':continue
        z=o.get('part','')
        if not z.startswith('maze.'):continue
        n=title(o)
        if z.startswith('maze.guard'):
            idx=next(i for i,l in enumerate(['力士玄武岩','棱角积灰','发髻黑石','背阴凿口','铁青石帛']) if l in o.name)
            put(o,obsidian[idx])
            parts['石像部件']+=1
        elif n=='石阵心':
            put(o,r.choice(levels));parts['台面']+=1
        elif z in ('maze.pillar','maze.low'):
            if n in ('水蚀白顶','细凿棱'):put(o,wear)
            else:put(o,r.choice(coat))
            parts['水桩构件']+=1
        elif z=='maze.neck' or z=='maze.walk':
            put(o,r.choice(coat) if n not in ('烟青铺板','丁砌踏梁','桥首覆莲头') else wear)
        elif z=='maze.cross':
            put(o,wear);parts['压板']+=1
    print('实测石材',parts,flush=True)
    assert parts['压板']==4
    return dict(parts)

def feet(s,m,adjust=False):
    # 不让六尊石像陷入踏方。各自复查两脚对应的石面，而非以物件原点计高。
    floor=surface([o for o in objects(s,'maze.platforms') if title(o)in ('武士足下踏方','石阵心','草台','护缘条石')])
    out=[]
    for i in range(1,7):
        group=objects(s,'maze.guard'+str(i))
        if not group:continue
        piece=next(o for o in group if '力士玄武岩'in o.name)
        if adjust and piece.data.users>1:piece.data=piece.data.copy()
        assert len(group)==5
        for side in (-1,1):
            lowfoot=min(v.co.z for v in piece.data.vertices if v.co.x*side>0)
            sole=[v for v in piece.data.vertices if v.co.x*side>0 and v.co.z<lowfoot+.0002]
            assert len(sole)>16,len(sole)
            def gaps():
                vals=[]
                for v in sole:
                    w=piece.matrix_world@v.co
                    q=floor.ray_cast((w.x,w.y,.463),(0,0,-1),.695)[0]
                    if q is None:raise AssertionError((piece.name,list(w)))
                    vals.append(w.z-q.z)
                return vals
            before=min(gaps())
            if adjust:
                dz=(.000183-before)/piece.matrix_world.to_scale().z
                assert abs(dz)<.033,(i,side,dz)
                for v in piece.data.vertices:
                    if v.co.x*side>0 and v.co.z<.211:
                        v.co.z+=dz*min(1,(.211-v.co.z)/.152)
            g=gaps();low=min(g)
            assert 0<=low<.00057,(i,side,low)
            out.append((i,side,low,max(g),len(g)))
        if adjust:piece.data.update()
        bpy.context.view_layer.update()
        assert not surface([piece]).overlap(floor),(i,'像脚入石')
    print('双足复核',len(out),out[:2],flush=True)
    assert len(out)==(12 if m['石台状态']=='maze' else 0)
    return out

def lens(s,m,k):
    def pose(stem,eye,tgt,f,span=None):
        for nm in (stem,'six_'+stem,'risen_'+stem):
            if nm in s.objects:camera(s,m,nm,eye,tgt,f,span)
    pose('mazepost_side',(-29.847,-98.873,1.533),(-34.037,-97.823,.764),29)
    pose('guardianward_front',(-40.654,-114.123,1.671),(-40.552,-109.109,1.244),29)
    pose('guardianward_reverse',(-37.718,-105.023,1.627),(-40.475,-109.025,1.217),28)
    pose('guardianward_side',(-35.351,-109.177,1.39),(-40.448,-109.059,1.251),32)
    pose('guardianward_wide',(-46.616,-115.884,3.064),(-40.798,-108.702,.977),21)
    pose('guardianward_plan',(-40.685,-108.834,57),(-40.685,-108.834,0),32,18.288)
    cam(s,m,'arrays_face',(-39.347,-107.391,2.049),(-40.38,-109.058,2.065),58,like='guardianward_reverse')
    cam(s,m,'arrays_feet',(-39.413,-107.775,.827),(-40.413,-109.116,.247),45,like='guardianward_side')
    cam(s,m,'arrays_ferry',(-39.085,-89.479,.312),(-39.771,-88.395,-.052),45,like='mazeleaf_front')
    cam(s,m,'arrays_trigger',(-32.97,-99.055,1.461),(-33.977,-97.781,.027),39,like='mazepost_front')
    if k=='maze':
        for j in range(1,7):
            name='arrays_hero'+str(j)
            x,y,z=m['cameras'][name]['target']
            eye=V(m['cameras'][name]['eye']);dis=(eye-V((x,y,z)))
            eye=V((x,y,z))+dis*1.27
            eye.z=1.583
            camera(s,m,name,eye,(x,y,1.244),26)
def lighting(s,m):
    col=getcol(s,'maze.platforms')
    for o in s.objects:
        if o.type=='LIGHT'and o.data.type=='SUN':
            o.data.angle=.408;o.data.energy*=.832
    s.view_settings.exposure+=.513
    for i,(p,t,f,e)in enumerate([
      ((-35.62,-105.32,7.64),(-40.38,-109.08,1.28),9.61,2314),
      ((-45.7,-114.21,5.32),(-40.61,-109.18,.91),8.55,1682),
      ((-34.43,-89.19,10.63),(-34.06,-97.56,.12),22.42,3401),
      ((-52.53,-92.99,8.83),(-53.24,-87.3,.22),13.18,2082)]):
        area(s,col,'湖面偏光'+str(i+1),p,t,(f,f*.718),e,(1,.932,.839)if i%2==0 else(.835,.929,1))
def refine(s,m,k):
    m['石台状态']=k
    assemble(s,m)
    m['湖阵石材']=stones(s)
    m['守阵足位']=feet(s,m,True)
    lens(s,m,k)
    lighting(s,m)
    s['守阵像']='六尊分别据实机对应的站位和发髻立像。石质、腰帛纹路与八角台接缝为造型推断。'if k=='maze'else'六处均为空台，保留原踏方和桥梁。'
    bpy.context.view_layer.update()
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(('banks03' if k=='maze' else 'banks01')if src=='bankmix' else src,k)
        refine(s,m,k)
        persist(folder,k,s,m)
