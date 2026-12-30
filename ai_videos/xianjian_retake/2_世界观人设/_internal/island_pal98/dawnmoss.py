"""墓园。林隙晨光在旧冢向阳坡，背阴仍深。只调同一组面材和实际照度。"""
import sys,os,math
sys.path.insert(0,os.path.dirname(__file__))
from mathutils import Vector as V
from levels import load,persist,D
from lichens import shade
import bpy
def glean(s,m,strength,soils):
    q=[]
    for mt in bpy.data.materials:
        if any(t in mt.name for t in ('陈土 · 迎阴草绒','旧冢 · 湿苔')):
            wet='湿苔'in mt.name
            n=next(n for n in mt.node_tree.nodes if n.label=='侧坡苔衣 · 背阴散色')
            n.color_ramp.elements[0].color=(.076,.116,.064,1)if wet else (.087,.102,.071,1)
            n.color_ramp.elements[2].color=(1.041,1.325,.529,1)if wet else (.727,1.133,.473,1)
            n.color_ramp.elements[1].color=(.347,.585,.249,1)if wet else (.241,.473,.225,1)
            m['林下返青'][mt.name]['色层']=[list(e.color)for e in n.color_ramp.elements]
        elif '新冢 · 黄土'in mt.name:
            shade(mt,(.166*soils,.246*soils,.264*soils))
            bs=next(n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Specular IOR Level'].default_value=.124
            q.append(mt.name)
    eye=V((2.958,37.354,1.436));target=V((1.318,37.716,.28))
    col=s.objects['墓园草地'].users_collection[0]
    data=bpy.data.lights.new('树隙 · 东坡','SPOT')
    data.energy=strength;data.spot_size=.78;data.spot_blend=.776
    data.color=(1.0,.952,.843)
    data.shadow_soft_size=.08
    obj=bpy.data.objects.new(data.name,data);col.objects.link(obj)
    obj.location=eye;obj.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
    obj['part']='lights.chambers'
    m['林隙光照']=dict(新土=q,聚光位置=list(eye),方向点=list(target),光源=strength,新土层数=soils)
    bpy.context.view_layer.update()
    return data
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        glean(s,m,1222,1.76)
        persist(folder,k,s,m)
