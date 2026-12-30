"""Make a small, relocatable Blender assembly by linking every base object exactly once.

blender --background --factory-startup --python-exit-code 1 --python assemble.py -- ENV026
Use --check to re-open committed assemblies, --unpacked PATH to test an extracted site package.
"""
from __future__ import annotations

from collections import Counter,defaultdict
from pathlib import Path
from math import hypot
import json
import sys
import os

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent),str(HERE)]
from spaces import (SCHEMA,assembly_digest,entries,inheritance,paths,read,registered_nodes,
                    require,save,sha,validate_registration)


def extent(obj):
    mat=obj.matrix_world
    corners=[tuple(mat@Vector(corner)) for corner in obj.bound_box]
    return tuple(min(axis) for axis in zip(*corners))+tuple(max(axis) for axis in zip(*corners))


def center(b):
    return tuple((a+v)*.5 for a,v in zip(b,b[3:]))


def union(boxes):
    require(boxes, '没有实体几何的空集合')
    return [round((min if i<3 else max)(axis),4) for i,axis in enumerate(zip(*boxes))]


def distribute(site, objects, plan):
    """Split selected cross-building work layers by fitted extents. Leave indivisible sets together."""
    owners={name:k for k,n in entries(plan).items() for name in n.get('collections',())}
    cameras={cam:k for k,n in entries(plan).items() for cam in n.get('cameras',())}
    # The source plates share roof layers. Assign roof objects with a host building before exporting.
    houses={}
    if site=='ENV024':
        for group,rows in objects.items():
            label=owners[group]
            if label.startswith('h') and label[1:].isdigit():
                houses[label]=center(union([extent(o) for o in rows if o.type=='MESH']))
    def room(group,o):
        root=owners[group]
        if o.type=='CAMERA':
            return cameras[o['id']]
        x,y,z=center(extent(o)) if o.type=='MESH' else tuple(o.matrix_world.translation)
        g=group.split(' · ',1)[-1]
        if site=='ENV021':
            if root=='west':
                if o.type=='MESH':
                    b=extent(o)
                    if b[3]-b[0]>11.7 or b[4]-b[1]>11.8:return 'west'
                if y>24.0:
                    return 'north-room' if x<-22.95 else 'upper-room'
                if x<-24.58 and y<21.2:return 'west-stairs'
                if '揭顶' in g or z>10.0 and ('帷幔' in g or '托架' in g):return 'west-suite'
                return 'west-bed'
            if root=='east':return 'watch' if x>29.91 else 'books'
        if site=='ENV022':
            if root=='sleep':
                return 'east' if x>0 else 'west'
            if root in ('east','west'):
                if o.type=='MESH':
                    b=extent(o)
                    if b[2]<8.12 or b[5]>13.4:return root
                return root+'-bedroom'
            if root=='loft':
                return 'chimes' if x<0 else 'scriptorium'
        if site=='ENV023' and root=='homes':
            level='upper' if '揭顶' in g or z>=4.3 and ('折角窗' in g or '灶台' in g) else 'lower'
            b=extent(o) if o.type=='MESH' else None
            if x>=-21.88 or (b and b[4]-b[1]>8.05):return level
            return level+('-south' if y<10.482 else '-middle' if y<17.509 else '-north')
        if site=='ENV024':
            if g=='揭顶 · 街坊':
                return min(houses,key=lambda k:hypot(houses[k][0]-x,houses[k][1]-y))
            if g=='揭顶 · 哨楼':return 'wguard' if x<0 else 'eguard'
        if site=='ENV026':
            if g=='揭顶 · 街坊瓦脊与楼板':
                return 'block'+str(min(range(1,7),key=lambda i:abs(z-(i-1)*11.52-6)))
            if g=='揭顶 · 环街廊顶':return 'ring2' if z<25 else 'ring4'
            if g in ('第二层 · 两列五跨石廊与街门','揭顶 · 水庭回廊与静室'):
                if o.type=='MESH':
                    b=extent(o)
                    if b[3]-b[0]>12 and b[1]<10 and b[4]>20:return 'fount'
                if y>=26.1:return 'quiet-house'
                if y<4.04 or abs(x-186.46)<3.85:return 'herb-gate'
                return 'west-portico' if x<186.46 else 'east-portico'
        return root
    buckets=defaultdict(list)
    for source,objects_in_group in objects.items():
        for o in objects_in_group:
            buckets[room(source,o),source].append(o)
    return buckets


def collection(title, **props):
    item=bpy.data.collections.new(title)
    for k,v in props.items():item[k]=v
    return item


def configure(scene,world,cam):
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1
    scene.camera=cam
    scene.world=world
    scene.render.resolution_x=1920
    scene.render.resolution_y=1080
    scene.render.resolution_percentage=100
    scene.render.engine='CYCLES'
    scene.cycles.samples=48
    scene.cycles.use_denoising=True
    scene['坐标']='米 · X 向东 / Y 向北 / Z 向上'
    scene['装配说明']='底稿使用相对链接。选择场景切换状态。直接链接本工程中的分区或建筑集合即可保留同一份网格。'


def build(site,folder,directory,plan,audit,target):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    model=folder/(site+'.blend')
    base=sha(model)
    require(base==audit['blend_sha256'] and not audit['errors'],site+' 底稿失效')
    with bpy.data.libraries.load(str(model),link=True) as (src,dst):
        require(set(src.collections)==set(audit['collections']),src.collections)
        dst.collections=list(audit['collections'])
        # Some atmospheric volumes and light sources are linked directly to the scene root.
        dst.objects=list(src.objects)
        dst.worlds=['环境天光']
    source={c.name:c for c in dst.collections}
    world=dst.worlds[0]
    require(world and len(bpy.data.libraries)==1,site+' 世界设置或依赖不符')
    objects={}
    for name,c in source.items():
        require(not c.children,'底稿集合已重组 '+name)
        objects[name]=list(c.objects)
    grouped={o for row in objects.values() for o in row}
    directly_linked=set(dst.objects)-grouped
    require(len(grouped)==sum(map(len,objects.values())) and len(grouped)+len(directly_linked)==audit['objects'],
            site+' 物件归属有缺失或重复')
    # Evaluate transforms *before* measuring. A library can store a stale matrix_world on a
    # parentless object until it is first evaluated in the destination dependency graph.
    scratch=bpy.context.scene.collection
    for c in source.values():scratch.children.link(c)
    for o in directly_linked:scratch.objects.link(o)
    bpy.context.view_layer.update()
    buckets=distribute(site,objects,plan)
    for c in source.values():scratch.children.unlink(c)
    for o in directly_linked:scratch.objects.unlink(o)
    spec=entries(plan)
    wrappers={}
    for i,(key,meta) in enumerate(spec.items()):
        label=f'{i:02d} · '+(plan['instance']+' · ' if key==plan['instance'] else '')+meta['title']
        group=collection(label,site=site,instance=plan['instance'],space=key,parent_space=meta['parent'] or '')
        group.color_tag={'building':'COLOR_04','room':'COLOR_03','floor':'COLOR_05','courtyard':'COLOR_06',
                         'district':'COLOR_02'}.get(meta['kind'],'COLOR_07')
        wrappers[key]=group
        if meta['kind'] not in ('场地','实例'):
            group.asset_mark()
            group.asset_data.description=' / '.join((site,key,meta['title']))
    for key,n in spec.items():
        if n['parent']:wrappers[n['parent']].children.link(wrappers[key])
    if directly_linked:
        sky=collection('场地全局 · 空气与光效',source_group='root')
        for o in sorted(directly_linked,key=lambda obj:obj.name):sky.objects.link(o)
        wrappers[plan['instance']].children.link(sky)
    base_camera=None
    for (space,name),group_objects in buckets.items():
        source_collection=source[name]
        # A complete group can be linked as-is. Partial groups own references, never copied objects.
        if len(group_objects)==len(objects[name]):
            target_group=source_collection
        else:
            target_group=collection(name+' · '+space,source_group=name)
            for attr in ('hide_render','hide_viewport','hide_select'):
                setattr(target_group,attr,getattr(source_collection,attr))
            for obj in group_objects:
                target_group.objects.link(obj)
        wrappers[space].children.link(target_group)
        for obj in group_objects:
            if obj.type=='CAMERA' and obj['id']=='front':base_camera=obj
    instance=plan['instance']
    main=bpy.context.scene
    main.name='00 · 正常 · '+plan['title']
    main['state']='normal'
    main['site']=site
    main['instance']=instance
    main['底稿指纹']=base
    main.collection.children.link(wrappers[site])
    configure(main,world,base_camera)
    require(base_camera is not None,site)
    if plan['variants']:
        from changes import add_changes
        changes=add_changes(site,plan,wrappers)
        require(set(changes)==set(plan['variants']),'状态缺项')
        for index,(key,row) in enumerate(plan['variants'].items(),1):
            scene=bpy.data.scenes.new(f'{index:02d} · '+row['title']+' · '+spec[row['at']]['title'])
            scene['state']=key
            scene['site']=site
            scene['instance']=instance
            scene['inherits']=row['inherits']
            scene['scope']=row['at']
            scene['说明']=row['description']
            scene.collection.children.link(wrappers[site])
            for ancestor in inheritance(plan['variants'],key):
                scene.collection.children.link(changes[ancestor])
            camera=next(o for o in main.objects if o.type=='CAMERA' and o.get('id')==row['proofs'][-1])
            configure(scene,world,camera)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.clip_end=6000
                space.region_3d.view_perspective='CAMERA'
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
    bpy.context.view_layer.update()
    bpy.data.libraries[0].filepath='//../../'+model.name
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)


def inspect(target,model,plan,layout,audit):
    """After re-opening, verify the exact reference graph, including all camera and object owners."""
    bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False,use_scripts=False)
    site=plan['site']
    instance=plan['instance']
    spec=entries(plan)
    require(len(bpy.data.libraries)==1,'引用的几何源必须唯一')
    lib=bpy.data.libraries[0]
    require(lib.filepath.replace('\\','/')=='//../../'+model.name and
            Path(bpy.path.abspath(lib.filepath)).resolve()==model.resolve() and not lib.is_missing,lib.filepath)
    require(sha(model)==audit['blend_sha256'],'底稿已更改')
    base={o for o in bpy.data.objects if o.library}
    require(len(base)==audit['objects'] and sum(o.type=='MESH' for o in base)==audit['meshes'],f'{site} 数量不符 {len(base)}')
    for o in base:
        require(o.library==lib and not o.is_missing and (not o.data or o.data.library==lib and not o.data.is_missing),
                '对象依赖损坏 '+o.name)
    for im in bpy.data.images:
        require(not (im.source=='FILE' and im.filepath and not im.packed_file),'未打包的外部纹理 '+im.name)
    wrappers={c['space']:c for c in bpy.data.collections if not c.library and 'space' in c}
    require(set(wrappers)==set(spec),'集合树不完整')
    counted=Counter()
    details={}
    cameras={c['id']:c for c in layout['cameras']}
    def scan(key):
        c=wrappers[key]
        node=spec[key]
        expect={k for k,v in spec.items() if v['parent']==key}
        actual={g['space'] for g in c.children if not g.library and 'space' in g}
        require(actual==expect and not c.objects and c['site']==site and c['instance']==instance
            and c['parent_space']==(node['parent'] or ''),'父级集合错误 '+key)
        direct=[]; bounds=[]
        for group in c.children:
            if not group.library and 'space' in group:continue
            require(not group.children,'底稿组有额外子层 '+group.name)
            direct.extend(group.objects)
            if not group.hide_render:
                bounds.extend(extent(o) for o in group.objects if o.type=='MESH' and not o.hide_render)
        counted.update(direct)
        local={o['id']:o for o in direct if o.type=='CAMERA'}
        require(set(local)==set(node.get('cameras',[])),'机位归属不符 '+key)
        for ident,obj in local.items():
            cam=cameras[ident]
            require((Vector(cam['eye'])-obj.matrix_world.translation).length<.001 and
                    (Vector(cam['target'])-Vector(obj['瞄准点_m'])).length<.001 and
                    abs(obj.data.lens-cam['lens'])<.001,key+' 机位偏离')
        total=len(direct)
        for child in sorted(expect):
            info=scan(child)
            bounds.append(info['bounds'])
            total+=info['objects']
        require(bounds,site+' 没有实体的子空间 '+key)
        details[key]={'collection':c.name,'objects':total,'direct':len(direct),'bounds':union(bounds)}
        return details[key]
    scan(site)
    require(counted==Counter(base),'重复或遗漏的底稿物件')
    records={}
    states={s['state']:s for s in bpy.data.scenes}
    require(set(states)=={'normal',*plan['variants']} and len(states)==len(bpy.data.scenes),'场景数量不符')
    for key,scene in states.items():
        require(scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1,'单位不符')
        require(scene.world and scene.world.library==lib and scene.camera in base,scene.name)
        layers=inheritance(plan['variants'],key)
        require(list(scene.collection.children)==[wrappers[site]]+[next(c for c in bpy.data.collections
                if c.get('delta')==layer) for layer in layers],key+' 没有共享基础集合')
        require({o for o in scene.objects if o.library}==base,'场景有额外或缺失的外部物件')
        delta={o for o in scene.objects if not o.library}
        require(all(o.get('variant') in layers and (not o.data or not o.data.library) for o in delta),key+' 非增量物件')
        own=[o for o in delta if o.get('variant')==key]
        if key!='normal':
            state=plan['variants'][key]
            require(scene['scope']==state['at'] and scene['inherits']==state['inherits'],key+' 状态位置错误')
            require({o['change_space'] for o in own if o.type=='MESH'}==set(state['changes']),key+' 变化清单错误')
            for parent in layers[:-1]:
                require(set(states[parent].objects)<=set(scene.objects),'丢失前置状态')
        records[key]=dict(scene=scene.name,inherited=layers[:-1],added=len(own),local=len(delta),
                          geometry=sum(o.type=='MESH' for o in own))
    require(sum(r['added'] for r in records.values())==len(bpy.data.objects)-len(base),'独立场景出现重复对象')
    data={'schemaVersion':SCHEMA,'units':'m','axes':layout['axes'],'site':site,'instance':instance,
          'base':audit['blend_sha256'],'layout':audit['layout_sha256'],'assembly':sha(target),
          'nodes':registered_nodes(plan,details),'passages':layout['structure']['links'],'variants':plan['variants'],
          'scenes':records}
    return validate_registration(data,plan,layout,audit)


def process(site,check=False,unpacked=None):
    folder,directory,plan,layout,audit=paths(site)
    require(sha(folder/'_internal/layout.json')==audit['layout_sha256'],'坐标失效')
    if unpacked:
        folder=unpacked/site
        directory=folder/'instances'/plan['instance']
        check=True
    dest=directory/(plan['instance']+'.blend')
    index=directory/(plan['instance']+'_spaces.json')
    if not check:
        candidate=dest.with_suffix('.next.blend')
        build(site,folder,directory,plan,audit,candidate)
    else:candidate=dest
    data=inspect(candidate,folder/(site+'.blend'),plan,layout,audit)
    meta=directory/'_internal/assembly_check.json'
    if check:
        require(data==read(index),'空间登记与重开结果不同')
        if not unpacked:
            stamp=read(meta)
            require(stamp['worker']==assembly_digest(directory) and stamp['spaces']==sha(index) and
                    stamp['plan']==sha(directory/'_internal/space_plan.json'),'装配版本过期')
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        os.replace(candidate,dest)
        save(index,data)
        save(meta,dict(worker=assembly_digest(directory),plan=sha(directory/'_internal/space_plan.json'),
                       spaces=sha(index),model=data['base'],layout=data['layout'],assembly=data['assembly'],
                       blender=bpy.app.version_string,linked=audit['objects'],scenes=data['scenes']))
    print('ASSEMBLY',site,len(data['nodes'])-2,'spaces',audit['objects'],'linked',dest.stat().st_size,
          'bytes',len(data['scenes']),'states',flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for key in [s for s in args if s.startswith('ENV')]:
        process(key,'--check' in args,Path(args[args.index('--unpacked')+1]).resolve() if '--unpacked' in args else None)
