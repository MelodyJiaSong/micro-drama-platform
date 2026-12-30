"""从南岸实际林隙取全桥。对桥口近景做视锥和遮蔽检查，在原地调整连阴石板的积水和接缝。"""
import os,sys,math
sys.path.insert(0,os.path.dirname(__file__))
import bpy
from memorial import camera
from levels import load,persist,D
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
from littoral import title
from stonefinish import put
def plane(s):
    # 在真实三十六块石板的接缝着色。按各自的边界坐标取宽，横缝不在同一板中间平铺。
    boards=[o for o in s.objects if title(o)in ('桥身续石','桥面整石')and o.get('part')in('stonegate.bridge','lotus.span')]
    assert len(boards)==36
    learned={}
    for o in boards:
        src=o.active_material
        if src not in learned:
            mt=src.copy()
            mt.name='长桥雨缝 · '+src.name
            learned[src]=mt
            t=mt.node_tree
            b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
            def add(ty,x,y):
                n=t.nodes.new('ShaderNode'+ty)
                n.location=(b.location.x+x,b.location.y+y-2050)
                return n
            def link(x,y):t.links.new(x,y)
            tex=add('TexCoord',-1798,-41)
            pos=add('NewGeometry',-1764,-424)
            sep=add('SeparateXYZ',-1515,-5)
            link(tex.outputs['Generated'],sep.inputs[0])
            div=add('Math',-1342,24);div.operation='SUBTRACT';div.inputs[0].default_value=1.
            link(sep.outputs['Y'],div.inputs[1])
            d=add('Math',-1103,26);d.operation='MINIMUM'
            link(sep.outputs['Y'],d.inputs[0]);link(div.outputs[0],d.inputs[1])
            e=add('MapRange',-866,93);e.interpolation_type='SMOOTHERSTEP'
            for i,p in enumerate((.0,.033,.089,1.),1):e.inputs[i].default_value=p
            link(d.outputs[0],e.inputs[0])
            rand=add('ObjectInfo',-1702,-832)
            rain=add('TexNoise',-1374,-449);rain.noise_dimensions='4D'
            link(pos.outputs['Position'],rain.inputs['Vector']);link(rand.outputs['Random'],rain.inputs['W'])
            rain.inputs['Scale'].default_value=12.661
            rain.inputs['Detail'].default_value=6.138;rain.inputs['Roughness'].default_value=.689
            streak=add('MapRange',-914,-316)
            for i,p in enumerate((.299,.711,.364,1.32),1):streak.inputs[i].default_value=p
            link(rain.outputs['Fac'],streak.inputs[0])
            water=add('Math',-641,-5);water.operation='MULTIPLY';link(streak.outputs[0],water.inputs[0]);link(e.outputs[0],water.inputs[1])
            mixed=add('VectorMath',-404,-33);mixed.operation='SCALE'
            base=b.inputs['Base Color']
            if base.is_linked:link(base.links[0].from_socket,mixed.inputs[0])
            else:mixed.inputs[0].default_value=base.default_value[:3]
            link(water.outputs[0],mixed.inputs['Scale']);link(mixed.outputs[0],base)
            # 石崖的哑光湿边和积水区保持不同，减轻远望大块镜面高光。
            coat=b.inputs['Coat Weight']
            if coat.is_linked:
                cover=add('Math',-327,-227);cover.operation='MULTIPLY'
                link(coat.links[0].from_socket,cover.inputs[0]);link(e.outputs[0],cover.inputs[1]);link(cover.outputs[0],coat)
            rough=add('MapRange',-542,-655)
            for i,p in enumerate((.31,.64,.084,.358),1):rough.inputs[i].default_value=p
            link(rain.outputs['Fac'],rough.inputs[0]);link(rough.outputs[0],b.inputs['Coat Roughness'])
            b.inputs['Specular IOR Level'].default_value=.189
        put(o,learned[src])
    return [x.name for x in learned.values()]
def glimpse(s,m):
    """只动相机，寻找树隙。近处实体无穿帮，入口双像各作两边界和三处表面检查。"""
    pair=[v for n,v in m['造像细节'].items()if v['anchor'][1]<-25]
    assert len(pair)==2
    # 表面检查剔除反打人物占位。工程勘景层的实景物件可正常被挡。
    log={}
    for suffix,places in {
        'reverse':[(3.571,-45.996,1.632,17.12,3.46,-21.242,.027),(3.546,-45.62,1.654,15.92,3.54,-23.8,.024)],
        'wide':[(3.525,-46.423,2.48,17.28,3.527,-34.862,.313),(3.561,-46.227,2.308,17.03,3.541,-35.172,.247),
                (3.519,-46.016,2.364,16.52,3.546,-33.402,.051),(3.649,-45.97,2.109,16.12,3.534,-34.05,.134)],
        'side':[(10.314,-45.677,2.067,17.985,4.216,-34.561,.531),(9.584,-45.717,1.925,18.631,4.073,-35.588,.426),(8.332,-45.252,1.91,20.5,3.696,-37.172,.422),(8.63,-44.894,1.757,19.91,3.732,-37.512,.44),
                (8.152,-45.04,1.797,19.22,4.371,-37.146,.459),(7.817,-44.957,1.8,19.09,4.706,-37.689,.595)]
    }.items():
        key='bridgeback_'+suffix
        attempts=[]
        for x,y,z,mm,tx,ty,tz in places:
            eye=V((x,y,z))
            camera(s,m,key,eye,(tx,ty,tz),mm)
            bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get()
            cam=s.objects[key];frame=cam.data.view_frame(scene=s)
            points={};hits=[];errors=[]
            def hit(p):
                u=p-eye;ok,a,n,i,o,_=s.ray_cast(dg,eye,u.normalized(),distance=u.length)
                return ((a-eye).length,o)if ok else (9999.,None)
            for row in pair:
                a,b,c=row['anchor']
                pts=[world_to_camera_view(s,cam,V((a,b,c+h)))for h in (.02,2.111)]
                points[row['role']]=[[round(v,6)for v in pt]for pt in pts]
                if not all(.015<pt.x<.985 and .014<pt.y<.991 and pt.z>.2 for pt in pts):errors.append(row['role']+' 出框')
                for h in (.33,.84,1.31,1.83):
                    t,o=hit(V((a,b,c+h)))
                    if o and o.get('part','')!='lotus.landing':hits.append([row['role'],h,o.name,round(t,3)])
            a,b,d,e=frame
            stems=[]
            for r in range(10):
                for c in range(17):
                    u=(c+.5)/17;v=(r+.5)/10
                    co=d.lerp(b,u).lerp(e.lerp(a,u),v)
                    dst=(cam.matrix_world@co-eye).normalized()
                    t,o=hit(eye+dst*5.637)
                    if o and (eye+dst*t).z>.16 and o.get('part','').startswith(('forest.','outside.'))and o.get('part','')!='outside.ocean' and o.name not in stems:stems.append(o.name)
            result=dict(位置=list(eye),焦距=mm,画面框位=points,遮挡=hits,近景枝干=stems,出框=errors)
            attempts.append(result)
            print(key,mm,'挡',hits,stems,errors,flush=True)
            if not hits and not errors and not stems:break
        else:raise AssertionError((key,attempts))
        m['双像框位'][key]=points
        log[key]=attempts
    return log
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        m['桥面分缝']=plane(s)
        m['桥南实取']=glimpse(s,m)
        persist(folder,k,s,m)
