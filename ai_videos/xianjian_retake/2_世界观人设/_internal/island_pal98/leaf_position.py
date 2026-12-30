"""勘景替身只落在游戏实测过的接驳叶。保留调查坐标，按实际叶面高度安脚。"""
import sys,os,copy,math
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,D,bpy,Vec
from projectwalk import marker

def align_leaf(scene,meta):
    records=meta['maze']
    pads={tuple(ob['cell']):ob for ob in scene.objects if ob.get('part')=='maze.ferry' and 'cell' in ob}
    seen={tuple(p) for leg in records['jumps'] for p in leg}
    source=next(a for a in meta['rehearsal'] if a['area']=='mazeleaf')
    original=copy.deepcopy(source)
    collection=next(c for c in bpy.data.collections if c.name.startswith('mazeleaf ·'))
    parent=next(c for c in bpy.data.collections if collection in list(c.children))
    assert len(collection.objects)>10 and all(o.parent is None for o in collection.objects)
    chart={}
    for cell,aliases in [((55,12),['leafboard']),((87,17),['leafturn']),((80,11),['mazeleaf','leafride'])]:
        assert cell in seen and cell in pads
        leaf=pads[cell]
        leaf['layout_ref']='浮叶 %d,%d'%cell
        pos=leaf.matrix_world.translation.copy()
        assert math.dist(pos.xy,marker(*cell))<.001
        # 叶面在梗基有天然缺口。站在叶心背离缺口 13 cm 处，两只脚均须实测有承托。
        cut=(leaf.matrix_world @ leaf.data.vertices[1].co)-pos
        cut.z=0
        stand=pos-cut.normalized()*.13+Vec((0,0,.005))
        delta=stand-Vec(original['origin'])
        if cell==(80,11):
            person=source
            for ob in collection.objects: ob.location+=delta
        else:
            person=copy.deepcopy(original)
            meta['rehearsal'].append(person)
            sub=bpy.data.collections.new('接驳点 %d,%d · 站姿'%cell)
            parent.children.link(sub)
            for ob in collection.objects:
                new=ob.copy()
                new.location+=delta
                sub.objects.link(new)
        for point in [person['origin'],*person['joints'].values()]:
            point[:]=list(Vec(point)+delta)
        person['cell']=list(cell)
        for alias in aliases:
            ref=meta['cameras'][alias+'_front']['target']
            shift=Vec((pos.x-ref[0],pos.y-ref[1],0))
            for way in ['front','reverse','side','wide','plan']:
                name=alias+'_'+way
                cam=scene.objects[name]
                desc=meta['cameras'][name]
                cam.location+=shift
                desc['eye']=list(cam.location)
                desc['target']=list(Vec(desc['target'])+shift)
            chart[alias]=dict(cell=list(cell),leaf=leaf.name,base=list(pos),standing=list(stand),translation=list(shift))
        print('渡叶复位',cell,leaf.name,list(delta),flush=True)
    meta['ferryMarks']=chart
    scene['接驳校核']='实机地图18；上叶55,12，停泊80,11，折转87,17。三具替身独立静态校核，不表示三人同时过水。'
    bpy.context.view_layer.update()

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver
    folder.mkdir(exist_ok=True)
    for key in keys:
        _,m,s=load(src,key)
        align_leaf(s,m)
        persist(folder,key,s,m)
