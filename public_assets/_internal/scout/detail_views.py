"""Photograph the remaining spaces from the registered Blender base without saving it.

blender -b -t 2 --python-exit-code 1 -P public_assets/_internal/scout/detail_views.py -- ENV024 --draft h1
Plans and resumable checks belong to each instance. Drafts stay in the local review cache.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from math import acos, degrees, isfinite
from pathlib import Path
import sys

HERE=Path(__file__).resolve()
sys.path.insert(0,str(HERE.parents[1]))
from spaces import ROOT,read,require,save,sha

CACHE=ROOT.parent/'.cache/public_assets/details'
FORMAT='environment-details/v1'


def rig(row):
    """Only image-affecting inputs belong to the individual render receipt."""
    return {k:v for k,v in row.items() if k!='title'}


def validate(rows,graph,layout,full=True):
    ids=set()
    directions={}
    children={n['parent'] for n in graph['nodes'].values()}
    for key,row in rows.items():
        node=row['space']
        require(key==node.replace('-','_')+'_'+str(row['angle']) and key not in ids and
                row['angle'] in (1,2) and node in graph['nodes'] and node not in children,key)
        ids.add(key)
        require(row['title'] and len(row['eye'])==len(row['target'])==3 and
                all(isfinite(t) for t in [*row['eye'],*row['target']]),key)
        vec=[a-b for a,b in zip(row['eye'],row['target'])]
        length=sum(v*v for v in vec)**.5
        require(length>.2 and (row.get('width',0)>0 or 10<=row.get('lens',0)<=100),key)
        direction=[v/length for v in vec]
        for other in directions.get(node,[]):
            c=max(-1,min(1,sum(a*b for a,b in zip(other,direction))))
            require(degrees(acos(c))>=25,'需换到不同角度 '+key)
        directions.setdefault(node,[]).append(direction)
        require(set(row.get('cut',[]))<=set(layout['structure']['cutaway']),key)
    if full:
        for k,n in graph['nodes'].items():
            if k in children: continue
            require(len(n['cameras'])+len(directions.get(k,[]))>=2,'末级空间少于两个机位 '+k)


def digest(row):
    return sha256(json.dumps(rig(row),sort_keys=True,ensure_ascii=False).encode('utf-8')).hexdigest()


def load(site,draft):
    require(len(site)==6 and site.startswith('ENV') and site[3:].isdigit(),site)
    model=ROOT/'background'/site/(site+'.blend')
    folder=model.parent
    layout=read(folder/'_internal/layout.json')
    instance=layout['structure']['instance']
    directory=folder/'instances'/instance
    graph=read(directory/(instance+'_spaces.json'))
    plan=read(directory/'_internal/detail_plan.json')
    require(graph['site']==site and graph['instance']==instance==plan['instance'] and
            graph['base']==sha(model)==plan['model'] and graph['layout']==sha(folder/'_internal/layout.json'),site)
    validate(plan['shots'],graph,layout,full=not draft)
    dest=CACHE/site if draft else directory/'details'
    dest.mkdir(parents=True,exist_ok=True)
    audit=dest/'check.json' if draft else directory/'_internal/detail_check.json'
    stamp=dict(engine='CYCLES',worker=sha(HERE),base=graph['base'],width=640 if draft else 1920,
               samples=5 if draft else 32,instance=instance)
    old=read(audit) if audit.exists() else {}
    return model,layout,plan['shots'],dest,audit,dict(binding=stamp,
            views=old['views'] if old.get('binding')==stamp else {})


def run(site,draft,selected,cpu):
    import bpy
    import numpy as np
    from mathutils import Vector
    model,layout,rows,dest,audit,record=load(site,draft)
    stamp=record['binding']
    pending=[]
    require(set(selected)<=(set(rows)|{r['space'] for r in rows.values()}),'找不到指定机位')
    for key,row in rows.items():
        if selected and key not in selected and row['space'] not in selected:continue
        path=dest/(site+'_detail_'+key+'.jpg')
        old=record['views'].get(key,{})
        if old.get('camera')==digest(row) and path.is_file() and sha(path)==old['sha256']:
            print('REUSE',site,key,flush=True)
        else:
            pending.append((key,row,path))
    if not pending:return
    bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    require(scene.render.engine=='CYCLES',site)
    scene.cycles.device='CPU'
    if not cpu:
        try:
            prefs=bpy.context.preferences.addons['cycles'].preferences
            prefs.compute_device_type='OPTIX'
            prefs.refresh_devices()
            for dev in prefs.devices:
                dev.use=dev.type=='OPTIX'
                if dev.use:scene.cycles.device='GPU'
        except (TypeError,RuntimeError):
            pass
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=96
    scene.render.resolution_percentage=100
    scene.render.resolution_x=stamp['width']
    scene.render.resolution_y=stamp['width']*9//16
    scene.render.use_persistent_data=True
    scene.cycles.samples=stamp['samples']
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.035
    scene.cycles.adaptive_min_samples=4 if draft else 12
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=5
    cam=bpy.data.objects.new('空间补充机位',bpy.data.cameras.new('局部勘景'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.clip_start=.042
    cam.data.clip_end=3200
    cam.data.sensor_width=36
    lamp=bpy.data.objects.new('勘景补光',bpy.data.lights.new('勘景补光','AREA'))
    scene.collection.objects.link(lamp)
    lamp.data.shape='DISK'
    default_exposure=scene.view_settings.exposure
    lids={name:bpy.data.collections[name].hide_render for name in layout['structure']['cutaway']}
    print('READY',site,scene.cycles.device,len(pending),flush=True)
    for key,row,path in sorted(pending,key=lambda x:tuple(x[1].get('cut',[]))):
        for name,initial in lids.items():
            hide=initial or name in row.get('cut',[])
            if bpy.data.collections[name].hide_render!=hide:
                bpy.data.collections[name].hide_render=hide
        eye=Vector(row['eye'])
        target=Vector(row['target'])
        cam.location=eye
        cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
        cam.data.type='ORTHO' if row.get('width') else 'PERSP'
        if row.get('width'):cam.data.ortho_scale=row['width']
        else:cam.data.lens=row['lens']
        scene.view_settings.exposure=default_exposure+row.get('exposure',0)
        if lamp.hide_render!=('fill' not in row):lamp.hide_render='fill' not in row
        if not lamp.hide_render:
            pos,diameter,watts=row['fill']
            lamp.location=Vector(pos)
            lamp.rotation_euler=(target-Vector(pos)).to_track_quat('-Z','Y').to_euler()
            lamp.data.energy=watts
            lamp.data.size=diameter
        bpy.context.view_layer.update()
        tmp=path.with_suffix('.render.jpg')
        scene.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        image=bpy.data.images.load(str(tmp),check_existing=False)
        image.colorspace_settings.name='Non-Color'
        pixels=np.empty(len(image.pixels),dtype=np.float32)
        image.pixels.foreach_get(pixels)
        luma=pixels.reshape(-1,4)[:,:3]@np.array([.2126,.7152,.0722])
        bpy.data.images.remove(image)
        levels=[round(float(v),3) for v in np.quantile(luma,[.01,.5,.99])]
        require(draft or levels[2]-levels[0]>.115,site+' '+key+' 反差不足')
        tmp.replace(path)
        record['views'][key]=dict(camera=digest(row),file=path.name,sha256=sha(path),bytes=path.stat().st_size,
            levels=levels,black=round(float(np.mean(luma<.031)),4),white=round(float(np.mean(luma>.989)),4))
        save(audit,record)
        print('DETAIL',site,key,levels,scene.cycles.device,flush=True)
    require(stamp['base']==sha(model) and stamp['worker']==sha(HERE),'场地或渲染设置已更改')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('site')
    p.add_argument('--draft',action='store_true')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('keys',nargs='*')
    args=p.parse_intermixed_args(sys.argv[sys.argv.index('--')+1:])
    run(args.site,args.draft,args.keys,args.cpu)
