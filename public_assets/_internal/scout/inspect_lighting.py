"""Blender-only Cycles proofs for checking lenses, geometry and lighting. Never use as photographic references."""
from pathlib import Path
import hashlib,json,sys
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
ARGS=sys.argv[sys.argv.index('--')+1:]
FAST='--fast' in ARGS


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def render(site):
    if not (site.startswith('ENV') and len(site)==6 and site[3:].isdigit()):
        raise ValueError(site)
    src=ROOT/'background'/site/(site+'.blend')
    dest=(ROOT.parent/'.cache/public_assets/lighting'/site if FAST else src.parent/'_internal'/'lighting')
    dest.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    prefs=bpy.context.preferences.addons['cycles'].preferences
    scene.cycles.device='CPU'
    try:
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use=dev.type=='OPTIX'
            if dev.use:scene.cycles.device='GPU'
    except (TypeError,RuntimeError):
        pass
    scene.render.resolution_percentage=100
    width=640 if FAST else 1920
    scene.render.resolution_x=width
    scene.render.resolution_y=width*9//16
    scene.cycles.samples=5 if FAST else 24
    scene.cycles.max_bounces=5
    scene.cycles.use_denoising=True
    scene.render.use_persistent_data=True
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=94
    result=dict(blend_sha256=sha(src),device=scene.cycles.device,engine=scene.render.engine,
                purpose='lighting_and_geometry_check_only',views=[])
    pending=dest/'in_progress.json'
    state=dict(blend=result['blend_sha256'],width=width,samples=scene.cycles.samples,
               worker=sha(Path(__file__)),completed={})
    if pending.exists():
        old=json.loads(pending.read_text(encoding='utf8'))
        if all(old.get(key)==value for key,value in state.items() if key!='completed'):
            state=old
    for cam in [o for o in scene.objects if o.type=='CAMERA']:
        angle=cam['id']
        scene.camera=cam
        path=dest/(angle+'.jpg')
        last=state['completed'].get(angle)
        if last and path.exists() and sha(path)==last['sha256']:
            result['views'].append(last)
            print('LIGHT',site,angle,'resumed',flush=True)
            continue
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        image=bpy.data.images.load(str(path),check_existing=False)
        image.colorspace_settings.name='Non-Color'
        pixels=np.empty(len(image.pixels),dtype=np.float32)
        image.pixels.foreach_get(pixels)
        luma=pixels.reshape(-1,4)[:,:3]@np.array([.2126,.7152,.0722])
        bpy.data.images.remove(image)
        row=dict(id=angle,file=path.name,sha256=sha(path),levels=[round(float(v),3) for v in np.quantile(luma,[.01,.5,.99])],
                 dark_pct=round(float((luma<.031).mean())*100,2),bright_pct=round(float((luma>.989).mean())*100,2))
        result['views'].append(row)
        state['completed'][angle]=row
        tmp=pending.with_suffix('.tmp')
        tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        tmp.replace(pending)
        print('LIGHT',site,angle,row['levels'],row['dark_pct'],row['bright_pct'],flush=True)
    if sha(src)!=result['blend_sha256']:
        raise ValueError('Model changed during render, rerun the check')
    (dest/'check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    if pending.exists():pending.unlink()


for site in ARGS:
    if site!='--fast':render(site)
