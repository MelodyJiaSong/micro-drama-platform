"""宫门雨日与首访。只改门洞与入口石道的反射响应、门影下的回光和门外两名替身脚底。"""
import os,sys,math
sys.path.insert(0,os.path.dirname(__file__))
import bpy
from mathutils import Vector as V
from levels import D,load,persist
from insole import fit
from fenlight import caress
from memorial import camera

def scatter(s,wet):
    # 天井檐下散射。用完整门洞作遮蔽和接收域，内殿及侧室不参与本地补光。
    keep={'hallway.walls','hallway.doors','stonegate.walls','stonegate.doors'}
    targets=[]
    for o in s.objects:
        if o.type!='MESH' or o.get('part','') not in keep:continue
        if min((o.matrix_world@V(p)).y for p in o.bound_box)>4.47:continue
        targets.append(o)
    assert len(targets)>12
    receiver=bpy.data.collections.new('门枋与侧壁 · 天井反射')
    for o in targets:receiver.objects.link(o)
    lamps=s.objects['门前西壁'].users_collection
    col=next(t for t in lamps if t!=receiver)
    light=[]
    for label,eye,at,size,power in [
        ('石壁余光',(0,2.84,2.443),(0,.25,1.333),(2.08,2.19),123 if wet else 91),
        ('东壁漫射',(-.262,1.871,1.53),(.98,1.211,1.388),(1.86,2.47),36 if wet else 22),
        ('西壁漫射',(.262,1.671,1.433),(-.98,1.143,1.354),(2.39,2.37),46 if wet else 31)]:
        data=bpy.data.lights.new('檐下 · '+label,'AREA')
        data.energy=power;data.shape='RECTANGLE';data.size,data.size_y=size
        data.color=(.884,.954,1.)if wet else(1.,.943,.837)
        data.specular_factor=.08;data.spread=math.radians(139)
        o=bpy.data.objects.new('檐下 · '+label,data);col.objects.link(o)
        o.location=eye;o.rotation_euler=(V(at)-o.location).to_track_quat('-Z','Y').to_euler()
        o['part']='lights.chambers'
        o.light_linking.receiver_collection=receiver
        light.append([o.name,power])
    return dict(受光面=len(targets),回光=light)

def ground(s,wet):
    targets={}
    for o in s.objects:
        if o.type!='MESH' or o.get('part')!='stonegate.ground':continue
        if not o.name.startswith(('圆砾散铺','石径褐土')):continue
        flat=o.name.startswith('石径')
        for slot in o.material_slots:
            mt=slot.material
            if mt not in targets:
                cp=mt.copy();cp.name='宫径 · '+mt.name
                targets[mt]=cp
                bs=caress(cp,(.598,.567,.483)if wet else(.638,.642,.552))
                bs.inputs['Specular IOR Level'].default_value=.151 if wet else .236
                node=cp.node_tree.nodes;links=cp.node_tree.links
                sock=bs.inputs['Roughness']
                # 原来的深浅履痕沿用。雨水填平细孔，样板具有与石材观察尺度匹配的宽散高光。
                t=node.new('ShaderNodeMath');t.operation='MULTIPLY_ADD';t.location=(bs.location.x-355,bs.location.y-604)
                if sock.links:links.new(sock.links[0].from_socket,t.inputs[0])
                else:t.inputs[0].default_value=sock.default_value
                t.inputs[1].default_value=.509 if wet else .776
                t.inputs[2].default_value=(.351 if flat else .274) if wet else .156
                links.new(t.outputs[0],sock)
                cw=bs.inputs['Coat Weight']
                if cw.links:
                    u=node.new('ShaderNodeMath');u.operation='MULTIPLY';u.location=(bs.location.x-356,bs.location.y-817)
                    u.inputs[1].default_value=.184 if wet else .23;links.new(cw.links[0].from_socket,u.inputs[0]);links.new(u.outputs[0],cw)
                else:cw.default_value=(.014 if flat else .038)if wet else .007
                bs.inputs['Coat Roughness'].default_value=.478 if wet else .577
            slot.link='OBJECT';slot.material=targets[mt]
    assert len(targets)>=6
    return [x.name for x in targets.values()]

def dress(s,m,k):
    wet=k=='shuiyue_after'
    feet=fit(s,m,['stonegate'])
    notes=scatter(s,wet)
    notes['入口材质']=ground(s,wet)
    # 保留东西护像朝向和相对位置。以实景桥端作两尊护像的共同前景。
    if not wet and 'morning_wide'in m['cameras']:
        camera(s,m,'morning_wide',(3.439,-18.426,1.768),(2.136,-1.168,1.22),25.17)
    for name in ['after_stonegate_reverse'if wet else 'stonegate_reverse']:
        camera(s,m,name,(-.967,4.284,1.494),(.336,-1.047,1.254),25.236)
    for name in ['after_stonegate_plan'if wet else 'stonegate_plan']:
        if name not in m['cameras']:continue
        spec=m['cameras'][name];camera(s,m,name,spec['eye'],spec['target'],spec['lens'],spec['span']*1.073)
    bpy.context.view_layer.update()
    m['檐下入光']=notes
    print(notes,flush=True)

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        dress(s,m,k)
        persist(folder,k,s,m)
