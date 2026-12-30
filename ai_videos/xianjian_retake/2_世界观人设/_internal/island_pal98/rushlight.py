"""水月倒影。以水阵母版摄取独立莲台机位，保留地形、莲座实测和题字，单独控制石像与水面的曝光关系。"""
import sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,D
from memorial import camera
from shoals import feet
from waterstone import inspect_base
from ford import examine_ford
from tidaline import waterline
from niche import objects
from littoral import title
from fenlight import field
import bpy

def glaze(mt,grey):
    tree=mt.node_tree;nodes=tree.nodes
    for bs in [n for n in list(nodes) if n.type=='BSDF_PRINCIPLED']:
        x,y=bs.location
        # 浸水石的多孔表皮保留最初雕刻材质，在石灰华内作灰黄与暗孔分带。
        sock=bs.inputs['Base Color']
        mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.label='石灰华的湿润底色'
        mix.location=(x-46,y+714);mix.inputs[0].default_value=1
        if sock.is_linked:tree.links.new(sock.links[0].from_socket,mix.inputs[1])
        else:mix.inputs[1].default_value=sock.default_value
        mix.inputs[2].default_value=(*grey,1)
        position=nodes.new('ShaderNodeNewGeometry');position.location=(x-1072,y+1057)
        pore=nodes.new('ShaderNodeTexNoise');pore.location=(x-826,y+1036);pore.inputs['Scale'].default_value=15.73
        pore.inputs['Detail'].default_value=5.8;pore.inputs['Roughness'].default_value=.711
        tree.links.new(position.outputs['Position'],pore.inputs['Vector'])
        stain=nodes.new('ShaderNodeValToRGB');stain.location=(x-540,y+1096)
        lo,hi=stain.color_ramp.elements;lo.position=.285;lo.color=(.117,.134,.106,1.)
        hi.position=.637;hi.color=(1.05,1.01,.927,1.)
        stain.color_ramp.elements.new(.431).color=(.683,.631,.569,1.)
        tree.links.new(pore.outputs['Fac'],stain.inputs[0])
        local=nodes.new('ShaderNodeMixRGB');local.blend_type='MULTIPLY';local.inputs[0].default_value=.76;local.location=(x-67,y+1010)
        tree.links.new(mix.outputs[0],local.inputs[1]);tree.links.new(stain.outputs[0],local.inputs[2])
        tree.links.new(local.outputs[0],sock)
        for key,value in [('Specular IOR Level',.201),('Coat Weight',.019),('Coat Roughness',.447)]:
            if not bs.inputs[key].is_linked:bs.inputs[key].default_value=value

def local(s,m):
    receiver=bpy.data.collections.new('莲台石灰华 · 漫射受光面')
    grades={};maps=[]
    for o in objects(s,'maze.mercy'):
        if o.type!='MESH' or o.hide_render:continue
        receiver.objects.link(o)
        for slot in o.material_slots:
            mt=slot.material
            if not mt or not mt.use_nodes or mt in grades:continue
            if '水际观音'in mt.name or '水中月色石像' in mt.name:
                val=(.638,.575,.491)
            elif '水中月色座面'in mt.name:val=(.528,.527,.499)
            elif '水中月色石沿'in mt.name:val=(.686,.673,.592)
            else:continue
            glaze(mt,val);grades[mt]=val
    assert len(grades)>=2,list(x.name for x in grades)
    for name,power in [('西北天光',697),('东面石色',204)]:
        ob=s.objects['莲台 · '+name]
        ob.data.energy=power;ob.light_linking.receiver_collection=receiver
        ob.data.specular_factor=.082
    ocean=next(o for o in objects(s,'outside.ocean') if title(o)=='外海及莲湖')
    mt=ocean.active_material;ns=mt.node_tree.nodes
    for bs in [n for n in list(ns)if n.type=='BSDF_PRINCIPLED']:
        sock=bs.inputs['Base Color']
        layer=sock.links[0].from_node if sock.is_linked else None
        if not layer or layer.type!='MIX_RGB' or not layer.inputs[0].is_linked:continue
        rng=layer.inputs[0].links[0].from_node
        if rng.type!='MAP_RANGE' or abs(rng.inputs[2].default_value-17)>.002:continue
        for i,x in enumerate((2.4,14.,.156,0.),1):rng.inputs[i].default_value=x
        layer.inputs[2].default_value=(.038,.117,.138,1.)
        layer.label='水底青灰 · 不反射石像补光';maps.append(bs.name)
    assert maps
    m['莲台环境光']=dict(受光物件=len(receiver.objects),水下散射=maps,青石=[(a.name,b)for a,b in grades.items()],西北回光瓦=697,东侧回光瓦=204,依据='局部灯只照石雕与基座，保留衣背折线。湖面反射天光与岸色，不承受局部回光。')
    print('石雕与湖面',m['莲台环境光'],flush=True)

if __name__=='__main__':
    base,ver,k=sys.argv[sys.argv.index('--')+1:]
    assert k=='mercy'
    _,m,s=load(base,'maze')
    template=json.loads((D/'votive13/mercy_scout.json').read_bytes())
    assert field(s)==template['水陆共景']==m['水陆共景']
    for key in ['东来题字','莲台叶路','水面格心','台前脚底','grid','造像细节','莲台东缺口','净瓶与手印','莲台近水伴叶']:
        assert m[key]==template[key],key
    for name,c in template['cameras'].items():
        if name.startswith(('mercy','course_grace','course_arrival','course_letters','arrays_west')):
            ob=s.objects[name];ob.data.type='ORTHO' if c['span'] else 'PERSP'
            ob.data.clip_start=c['near'];camera(s,m,name,c['eye'],c['target'],c['lens'],c['span'])
    s.name='mercy';m['site']='mercy'
    s['阵与莲台']='地图 18 六像在位。台基、叶路与水陆造型同源。莲台补光在本工程只与雕像及台座联动。'
    m['莲台与守阵同源']=dict(母版=m['project'],阵态=m['石台状态'],相机核对=template['project'])
    local(s,m)
    bpy.context.view_layer.update()
    m['守阵足位']=feet(s,m,False)
    assert m['水面格心']==waterline(s,m)
    print('莲台、阵心',examine_ford(s,m,k)['pads'],flush=True)
    inspect_base(s,m)
    assert field(s)==template['水陆共景']
    folder=D/ver;folder.mkdir(exist_ok=True)
    persist(folder,k,s,m)
