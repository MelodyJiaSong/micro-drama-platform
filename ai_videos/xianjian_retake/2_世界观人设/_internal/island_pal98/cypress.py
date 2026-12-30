"""旧冢的潮苔只改两种既有表面响应。保持新土、石碑与照度作同帧对照。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,D
import bpy
def mulch(mat,wet):
    t=mat.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    slot=bs.inputs['Base Color'];original=slot.links[0].from_socket
    def add(node,x,y,label):
        a=t.nodes.new('ShaderNode'+node);a.label=label
        a.location=(bs.location.x+x,bs.location.y+y)
        return a
    p=add('NewGeometry',-1490,-1043,'旧冢地表')
    f=add('TexNoise',-1270,-1030,'绒毛与雨浸凹面')
    f.inputs['Scale'].default_value=15.3 if wet else 12.6
    f.inputs['Detail'].default_value=6.57
    f.inputs['Roughness'].default_value=.613
    f.inputs['Distortion'].default_value=.188
    t.links.new(p.outputs['Position'],f.inputs['Vector'])
    c=add('ValToRGB',-979,-1016,'侧坡苔衣 · 背阴散色')
    ramp=c.color_ramp;ramp.interpolation='EASE'
    ramp.elements[0].position=.335
    ramp.elements[0].color=(.049,.097,.041,1)if wet else(.057,.079,.043,1)
    ramp.elements[1].position=.694
    ramp.elements[1].color=(.693,.963,.32,1)if wet else(.37,.706,.33,1)
    ramp.elements.new(.529).color=(.192,.435,.119,1)if wet else(.118,.291,.106,1)
    t.links.new(f.outputs['Fac'],c.inputs[0])
    tint=add('MixRGB',-562,-1014,'留住扫描明纹 · 降低叶下漫反射')
    tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.
    t.links.new(original,tint.inputs[1]);t.links.new(c.outputs[0],tint.inputs[2])
    t.links.new(tint.outputs[0],slot)
    bs.inputs['Specular IOR Level'].default_value=.177 if wet else .084
    return [list(e.color)for e in ramp.elements]
def apply(s,m):
    mound=next(o for o in s.objects if o.name.startswith('覆土')and o.get('part','').startswith('tomb.grave')and o['part'].endswith('0'))
    changes={}
    for mat in mound.data.materials:
        assert any(a in mat.name for a in ('旧冢 · 湿苔','陈土 · 迎阴草绒'))
        users=[o for o in s.objects if o.type=='MESH'and mat.name in o.data.materials]
        assert all(o==mound or o.name.startswith('草冢 · 碎土苔叶') for o in users),[o.name for o in users]
        wet='湿苔'in mat.name
        changes[mat.name]=dict(关联=[o.name for o in users],色层=mulch(mat,wet))
    assert len(changes)==2
    m['林下返青']=changes
    print('返青',mound.name,changes,flush=True)
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        apply(s,m)
        persist(folder,k,s,m)
