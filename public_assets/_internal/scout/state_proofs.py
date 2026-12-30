"""Render the registered deltas from the shared cameras, leaving all base assets and scenes unchanged."""
from math import ceil,dist
from pathlib import Path
import sys
import bpy
from mathutils import Vector
import numpy as np

HERE=Path(__file__).resolve()
sys.path.insert(0,str(HERE.parents[1]))
from spaces import ROOT,paths,read,require,save,sha

ARGS=sys.argv[sys.argv.index('--')+1:]


def gpu(scene):
    scene.cycles.device='CPU'
    if '--cpu' in ARGS:return
    prefs=bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        for device in prefs.devices:
            device.use=device.type=='OPTIX'
            if device.use:scene.cycles.device='GPU'
    except (TypeError,RuntimeError):
        pass


def bounds(obj):
    world=obj.matrix_world
    corners=np.array([tuple(world@Vector(corner)) for corner in obj.bound_box])
    return corners.min(axis=0),corners.max(axis=0)


def occupied(scene,layout):
    """Conservative swept volume against the new objects only. Existing routes have their own audit."""
    rows=[]
    for name,way in [('主路线',layout['path'])]+[(b['name'],b['path']) for b in layout['structure']['branches']]:
        if len(way)<2:continue
        pts=[]
        for a,b in zip(way,way[1:]):
            pts.extend(np.linspace(a,b,1+ceil(dist(a,b)/.1)))
        xyz=np.array(pts)
        radius=.28
        low=xyz.min(axis=0)-[radius,radius,0]
        high=xyz.max(axis=0)+[radius,radius,1.85]
        obstacles=[]
        for o in scene.objects:
            if o.library or o.type!='MESH' or o.hide_render:continue
            lo,hi=bounds(o)
            if np.any(lo>high) or np.any(hi<low):continue
            xy=xyz[:,:2]
            d=np.maximum(lo[:2]-xy,0)+np.maximum(xy-hi[:2],0)
            collision=(xyz[:,2]+1.85>lo[2]) & (xyz[:,2]+.03<hi[2]) & (np.sum(d*d,axis=1)<radius**2)
            if np.any(collision):obstacles.append(o.name)
        require(not obstacles,f'{scene.name} {name} 增量进入通行范围 {obstacles[:6]}')
        rows.append(dict(name=name,samples=len(xyz),width=.56,height=1.85))
    return rows


def render(site):
    folder,directory,plan,layout,audit=paths(site)
    model=directory/(plan['instance']+'.blend')
    registry=read(directory/(plan['instance']+'_spaces.json'))
    require(sha(model)==registry['assembly'] and sha(folder/(site+'.blend'))==registry['base'],site)
    bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False,use_scripts=False)
    small='--fast' in ARGS
    dest=(ROOT.parent/'.cache'/'public_assets'/'change_tests'/site if small else directory/'states')
    dest.mkdir(parents=True,exist_ok=True)
    width=768 if small else 1920
    samples=6 if small else 36
    status=(dest if small else directory/'_internal')/'state_check.json'
    binding=dict(assembly=registry['assembly'],base=registry['base'],worker=sha(HERE),width=width,samples=samples)
    evidence=read(status) if status.exists() else {}
    if evidence.get('binding')!=binding:
        evidence=dict(binding=binding,proofs={},paths={})
    for key,row in plan['variants'].items():
        scene=next(s for s in bpy.data.scenes if s.get('state')==key)
        bpy.context.window.scene=scene
        bpy.context.view_layer.update()
        evidence['paths'][key]=occupied(scene,layout)
        gpu(scene)
        scene.render.resolution_percentage=100
        scene.render.resolution_x=width
        scene.render.resolution_y=width*9//16
        scene.cycles.samples=samples
        scene.cycles.max_bounces=5
        scene.cycles.volume_bounces=1
        scene.cycles.use_denoising=True
        scene.render.use_persistent_data=True
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=96
        for camera in reversed(row['proofs']):
            ident=key+'-'+camera
            file=dest/(site+'_state_'+key+'_'+camera+'.jpg')
            if file.is_file() and evidence['proofs'].get(ident,{}).get('sha256')==sha(file):continue
            cam=next(o for o in scene.objects if o.type=='CAMERA' and o.get('id')==camera)
            require(bool(cam.library),camera)
            scene.camera=cam
            scene.render.filepath=str(file)
            bpy.ops.render.render(write_still=True,scene=scene.name)
            image=bpy.data.images.load(str(file),check_existing=False)
            values=np.empty(len(image.pixels),dtype=np.float32)
            image.pixels.foreach_get(values)
            rgb=values.reshape(-1,4)[:,:3]
            light=rgb@np.array([.2126,.7152,.0722])
            levels=[round(float(i),4) for i in np.percentile(light,[1,50,99])]
            bpy.data.images.remove(image)
            require(levels[2]-levels[0]>.095,'画面曝光异常')
            proof=dict(state=key,camera=camera,file=file.name,sha256=sha(file),bytes=file.stat().st_size,
                       device=scene.cycles.device,levels=levels)
            evidence['proofs'][ident]=proof
            save(status,evidence)
            print('PROOF',site,ident,levels,flush=True)
        scene.render.use_persistent_data=False
    save(status,evidence)


for name in ARGS:
    if name.startswith('ENV'):render(name)
