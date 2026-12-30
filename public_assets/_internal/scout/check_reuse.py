"""Check that another Blender project can link nested public collections and place them twice.

Run from the repository root: python public_assets/_internal/scout/check_reuse.py [ENV026 ...]
Never writes to a source .blend or renders. The consumer project exists only in the test directory.
"""
from __future__ import annotations

import argparse
from datetime import datetime
from math import pi
import os
from pathlib import Path
from subprocess import run
import sys
import tempfile

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
from spaces import ROOT,inheritance,path_to,read,require,save,sha


def select_space(graph):
    nodes=graph['nodes']
    # Prefer a building with an inherited change. Otherwise test a building containing a registered room.
    buildings=[k for k,n in nodes.items() if n['kind']=='建筑']
    if not buildings:
        buildings=[k for k,v in nodes.items() if v['parent']==graph['instance']]
    def rank(key):
        rooms=[i for i,r in nodes.items() if r['kind']=='房间' and key in path_to(nodes,i)]
        return len(nodes[key]['states']),len(rooms),nodes[key]['objects']
    return max(buildings,key=rank)


def test_consumer(root,site):
    import bpy
    from mathutils import Matrix,Vector
    assets=root/'original'/'assets'/site
    folder=next((assets/'instances').iterdir())
    graph=read(next(folder.glob('*_spaces.json')))
    require(graph['site']==site,site)
    nodes=graph['nodes']
    assembly=folder/(graph['instance']+'.blend')
    base=assets/(site+'.blend')
    require(sha(assembly)==graph['assembly'] and sha(base)==graph['base'],'输入不一致')
    consumer=root/'original'/'work'/(site+'-consumer.blend')
    consumer.parent.mkdir(parents=True,exist_ok=True)
    moved=root/'relocated'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(consumer),compress=True)
    names={k:n['collections'][0] for k,n in nodes.items()}
    changes=graph['variants']
    deltas={k:'增量 · '+v['title'] for k,v in changes.items()}
    with bpy.data.libraries.load(str(assembly),link=True,relative=True) as (src,dst):
        expected=[*names.values(),*deltas.values()]
        require(set(expected)<=set(src.collections),'存在不能链接的集合 '+str(set(expected)-set(src.collections)))
        # Blender replaces the requested strings in this list in-place when the library closes.
        dst.collections=expected.copy()
    linked={c.name:c for c in dst.collections if c}
    require(set(linked)==set(expected) and len(expected)==len(linked),'集合名冲突或链接缺项 '+str(set(linked)^set(expected)))
    # All registered spaces are selectable. The children remain part of the very same parent collection.
    all_base=set(linked[names[site]].all_objects)
    require(len(all_base)==nodes[site]['objects'] and all(o.library and not o.is_missing for o in all_base),site)
    for key,name in names.items():
        n=nodes[key]
        group=linked[name]
        members=set(group.all_objects)
        require(group.get('space')==key and len(members)==n['objects'] and members<=all_base,key)
        if n['parent']:
            require(group in list(linked[names[n['parent']]].children),'子层未共用 '+key)
        if key not in (site,graph['instance']):
            require(group.asset_data is not None,'未标为可复用集合 '+key)
    focus=select_space(graph)
    shared=linked[names[focus]]
    contains={k for k in nodes if focus in path_to(nodes,k)}
    origin=Vector(nodes[focus]['placement']['origin'])
    variant=max(nodes[focus]['states'],key=lambda k:len(inheritance(changes,k)))
    state_keys=['normal',variant]
    # Separate shells represent two placements of a linked collection, never object copies.
    expected_extra=[]
    anchors=[Vector((2,3,1)),Vector((nodes[focus]['placement']['size'][0]+50,29,2))]
    links=[]
    for i,state in enumerate(state_keys):
        subset=bpy.data.collections.new('Placement '+str(i))
        subset.children.link(shared)
        selected={}
        for step in inheritance(changes,state):
            delta=linked[deltas[step]]
            require(delta['delta']==step,step)
            require(len(delta.all_objects)==graph['scenes'][step]['added'],step)
            for bucket in delta.children:
                targets={obj['change_space'] for obj in bucket.objects}
                require(len(targets)==1 and all(o.get('variant')==step for o in bucket.objects),bucket.name)
                key=next(iter(targets))
                require(bucket['target']==names[key],bucket.name)
                if key not in contains:continue
                subset.children.link(bucket)
                selected[bucket.name]=dict(state=step,space=key,objects=len(bucket.objects))
            require({v['space'] for v in selected.values() if v['state']==step}==
                    set(changes[step]['changes']).intersection(contains),step)
        expected_extra.append(selected)
        address=bpy.data.objects.new('Location '+str(i),None)
        address.instance_type='COLLECTION'
        address.instance_collection=subset
        bpy.context.scene.collection.objects.link(address)
        address.matrix_world=Matrix.Translation(anchors[i]) @ Matrix.Rotation(i*pi/2,4,'Z') @ Matrix.Translation(-origin)
        address['state']=state
        links.append(address)
    require({obj for obj in bpy.data.objects if not obj.library}==set(links),'下游出现本地几何对象')
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(consumer),compress=True,relative_remap=False)
    # Move the consumer and both dependencies to a different directory; do not move any originals.
    for f in (consumer,assembly,base):
        new=moved/f.relative_to(root/'original')
        new.parent.mkdir(exist_ok=True,parents=True)
        os.link(f,new)
    after=moved/consumer.relative_to(root/'original')
    bpy.ops.wm.open_mainfile(filepath=str(after),load_ui=False,use_scripts=False)
    require(len(bpy.data.libraries)==2,'工程依赖没有收敛到总装与唯一底稿')
    for lib in bpy.data.libraries:
        actual=Path(bpy.path.abspath(lib.filepath,library=lib.parent)).resolve()
        require(not lib.is_missing and actual.is_relative_to(moved) and actual.name in (base.name,assembly.name),
                '移动后仍引用旧目录 '+str((lib.filepath,actual)))
    scene=bpy.context.scene
    require(len(scene.objects)==2 and not any(not m.library for m in bpy.data.meshes),'生成了重复几何')
    refs=[]
    for i,state in enumerate(state_keys):
        ref=scene.objects['Location '+str(i)]
        require(ref['state']==state and ref.instance_type=='COLLECTION' and not ref.data,site)
        require(((ref.matrix_world @ origin)-anchors[i]).length<.001,'实例定位偏差')
        subset=ref.instance_collection
        refs.append(subset.children[names[focus]])
        extra=expected_extra[i]
        require(set(subset.children.keys())=={names[focus],*extra},'引入了其他建筑的变化')
        count=nodes[focus]['objects']+sum(bucket['objects'] for bucket in extra.values())
        require(len(subset.all_objects)==count and all(o.library and not o.is_missing and
                (not o.data or o.data.library and not o.data.is_missing) for o in subset.all_objects),'重开缺项')
    require(refs[0]==refs[1] and refs[0].library is not None,'两处实例未链接同一集合')
    # Check evaluated meshes in both placements, not just collection metadata.
    seen=[set(),set()]
    roots={scene.objects['Location '+str(i)]:i for i in range(2)}
    for part in bpy.context.evaluated_depsgraph_get().object_instances:
        if not part.is_instance or not part.parent or part.object.type!='MESH':continue
        owner=part.parent.original
        if owner not in roots:continue
        obj=part.object.original
        expect=owner.matrix_world @ obj.matrix_world
        require((expect.translation-part.matrix_world.translation).length<.002,'实例物件位置偏差 '+obj.name)
        seen[roots[owner]].add(obj)
    require(seen[0] and seen[0]<=seen[1],'依赖图中的重复放置不符')
    require(bool(seen[1]-seen[0])==(variant!='normal'),'增量与选择的状态不符')
    report=dict(site=site,instance=graph['instance'],spaces=len(nodes)-2,objects=len(all_base),
                focus=focus,title=nodes[focus]['title'],states=state_keys,linked=nodes[focus]['objects'],
                instances=2,local_meshes=0,shared_mesh_objects=len(seen[0]),delta_mesh_objects=len(seen[1]-seen[0]),
                additions=expected_extra[1],consumer_bytes=after.stat().st_size,
                blender=bpy.app.version_string,when=datetime.now().astimezone().isoformat(timespec='seconds'))
    save(root/(site+'.json'),report)
    print('REUSE',site,focus,report['linked'],report['states'],flush=True)


def main():
    from portable import BLENDER,CACHE,verify
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('sites',nargs='*')
    p.add_argument('--blender',default=BLENDER)
    p.add_argument('--resume',action='store_true')
    args=p.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True)
    worker=Path(__file__).resolve()
    sites=args.sites or sorted(path.parents[3].name for path in (ROOT/'background').glob(
        '*/instances/*/_internal/space_plan.json'))
    for key in sites:
        require(key in {f.name for f in (ROOT/'background').glob('ENV*') if f.is_dir()},key)
        with tempfile.TemporaryDirectory(dir=CACHE,prefix='link-check-') as temp:
            root=Path(temp).resolve()
            evidence=verify(key,root/'original/assets')
            dest=next((ROOT/'background'/key/'instances').glob('*/_internal/space_plan.json')).with_name('reuse_check.json')
            previous=read(dest) if dest.is_file() else {}
            stamp=dict(files=evidence['files'],archive=evidence['archive'],worker=sha(worker))
            if args.resume and previous.get('binding')==stamp:
                print('current',key,flush=True)
                continue
            job=run([args.blender,'--background','--factory-startup','--threads','2','--python-exit-code','1',
                    '--python',str(worker),'--',str(root),key],text=True,encoding='utf8',errors='replace',
                    cwd=root,capture_output=True)
            if job.returncode:raise RuntimeError((job.stdout+'\n'+job.stderr)[-2100:])
            result=read(root/(key+'.json'))
            require(result['site']==key and result['instances']==2 and result['local_meshes']==0,key)
            save(dest,dict(**result,binding=stamp))
            print('verified',key,result['title'],result['spaces'],result['shared_mesh_objects'],
                  result['delta_mesh_objects'],flush=True)


if __name__=='__main__':
    if '--' in sys.argv:
        args=sys.argv[sys.argv.index('--')+1:]
        test_consumer(Path(args[0]),args[1])
    else:
        main()
