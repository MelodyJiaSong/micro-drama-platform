"""Movable, non-rendering static scale guides kept inside the standalone Blender project."""
from math import tau,cos,sin
from mathutils import Vector
import bpy
from blocks import sides

LABEL='静态校核 · 人体比例与走位'
HEIGHT=1.70
ENVELOPE=(.60,1.90)


def silhouette():
    """One faceless scale figure. Sole, shoulder, eye line and crown are measured from the floor."""
    verts=[]
    faces=[]
    def rings(rows,n=16):
        offset=len(verts)
        for x,y,z,a,b in rows:
            for i in range(n):
                t=i*tau/n
                verts.append((x+cos(t)*a,y+sin(t)*b,z))
        faces.extend([tuple(k+offset for k in face) for face in sides(n,len(rows))])
    rings([(0,0,.782,.122,.09),(0,0,.912,.167,.116),(0,0,1.014,.131,.112),
           (0,0,1.196,.157,.135),(0,0,1.32,.199,.12),(0,0,1.396,.212,.104),
           (0,0,1.451,.085,.081),(0,0,1.525,.063,.068)])
    rings([(0,-.021,1.468,.043,.069),(0,-.014,1.509,.076,.094),(0,0,1.603,.091,.111),
           (0,.006,1.646,.081,.092),(0,.007,1.682,.058,.073),(0,.006,HEIGHT,.025,.03)])
    for d in [-1,1]:
        rings([(d*.103,-.053,0,.054,.131),(d*.103,-.057,.042,.055,.131),
               (d*.104,-.019,.078,.041,.067),(d*.103,0,.124,.038,.048),
               (d*.101,.024,.294,.061,.077),(d*.099,-.012,.478,.058,.069),
               (d*.087,-.008,.686,.082,.102),(d*.081,.0,.864,.083,.094)])
        rings([(d*.231,-.069,.755,.019,.032),(d*.233,-.072,.825,.027,.051),
               (d*.236,-.068,.91,.023,.027),(d*.244,-.019,1.075,.041,.05),
               (d*.233,.014,1.131,.034,.048),(d*.211,.017,1.301,.054,.062),
               (d*.191,0,1.378,.062,.092),(d*.183,.001,1.408,.039,.051)])
    mesh=bpy.data.meshes.new('1.70 m · 比例替身')
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
    return mesh


def guide_material(label,rgb):
    mat=bpy.data.materials.new(label)
    mat.diffuse_color=(*rgb,1)
    return mat


def add_scale(s):
    layout=s.layout
    spec=layout['structure']
    s.group(LABEL)
    group=s.active
    shape=silhouette()
    gold=guide_material('量测 · 身高',(1.,.433,.043))
    jade=guide_material('量测 · 路线',(.025,.876,.467))
    outline=guide_material('量测 · 净空',(.06,.581,1.))
    shape.materials.append(gold)
    def stroke(label,points,material,thickness,loc=(0,0,0)):
        data=bpy.data.curves.new(label,'CURVE')
        data.dimensions='3D'
        data.bevel_depth=thickness
        data.bevel_resolution=1
        data.materials.append(material)
        spline=data.splines.new('POLY')
        spline.points.add(len(points)-1)
        for p,co in zip(spline.points,points):p.co=(*co,1.)
        ob=s.item(label,data,loc)
        ob.hide_render=True
        return ob
    for station in spec['stations']:
        p=station['xyz']
        figure=s.item('比例替身 · '+station['name'],shape,p)
        figure.hide_render=True
        figure['站位']=station['name']
        figure['原位_m']=p
        figure['用途']='静态尺度，头顶高 1.70 m。蓝框为 0.60 × 1.90 m 检查断面。'
        frame=stroke('净空断面 · '+station['name'],[
            (-.3,0,.007),(.3,0,.007),(.3,0,1.9),(-.3,0,1.9),(-.3,0,.007)],outline,.008)
        frame.parent=figure
        r=station['radius']
        stroke('转身范围 · '+station['name'],[(p[0]+r*cos(tau*i/48),p[1]+r*sin(tau*i/48),p[2]+.025)
               for i in range(49)],gold,.013)
    tracks=[dict(name='主通路',path=layout['path'])]+spec['branches']
    for track in tracks:
        stroke('实测路线 · '+track['name'],[(x,y,z+.038) for x,y,z in track['path']],jade,.021)
    group.hide_render=True
    bpy.context.view_layer.update()
    bpy.context.view_layer.layer_collection.children[group.name].hide_viewport=True
    layout['scaleGuide']=dict(collection=group.name,figure_m=HEIGHT,envelope_m=list(ENVELOPE),stands=len(spec['stations']),
                              routes=len(tracks),purpose='static_only',default_hidden=True)
    s.scene['静态校核']='在大纲视图打开「'+group.name+'」的眼睛。替身可移动，蓝框随行。此集合不会被渲染。'


def check_scale(layout,scene,errors):
    instruction=layout['scaleGuide']
    name=instruction['collection']
    group=scene.collection.children.get(name)
    layer=bpy.context.view_layer.layer_collection.children.get(name)
    if not group or not layer or not layer.hide_viewport or not group.hide_render:
        errors.append('Scale overlay is missing or visible')
        return
    spec=layout['structure']
    by_name={o.get('站位'):o for o in group.objects if o.type=='MESH'}
    tracks=[o for o in group.objects if o.name.startswith('实测路线 · ')]
    if (not all(o.hide_render for o in group.objects) or len(tracks)!=len(spec['branches'])+1 or
            instruction['stands']!=len(by_name) or len(by_name)!=len(spec['stations'])):
        errors.append('Scale group coverage')
    for station in spec['stations']:
        ob=by_name.get(station['name'])
        if not ob:
            errors.append('Missing scale figure '+station['name'])
            continue
        z=[v.co.z for v in ob.data.vertices]
        width=max(abs(v.co.x)*2 for v in ob.data.vertices)
        if (abs(max(z)-HEIGHT)>.0001 or abs(min(z))>.0001 or width>ENVELOPE[0] or
                (ob.location-Vector(station['xyz'])).length>.001):
            errors.append('Scale figure mismatch '+station['name'])
    return dict(stands=len(by_name),routes=len(tracks),height_m=HEIGHT,rendered=False)
