"""Reproducible cutaways and study renders from the actual saved .blend. Never rewrites the scene."""
from hashlib import file_digest
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]

# Orthographic views keep parallel walls parallel. A landscape frame follows the longer wall.
# Title, camera-to-target displacement, centre, orthographic width, optional lens.
PLATES = {
    'ENV001': {'open': ('石院与焙坊', (4, -16, 48), (0, .16, 1.1), 20.15, 0)},
    'ENV002': {'open': ('桥头、水轮与抄纸间', (-13, -22, 63), (6.6, 7.5, 1.49), 32.25, 0)},
    'ENV005': {'open': ('南门、跨池石道与北坡', (21, -5, 53), (0, 14.37, 2.32), 49.13, 0)},
    'ENV007': {'open': ('南坡与两翼驿房', (4, -17, 57), (0, 2.735, 1.47), 20.44, 0),
               'west': ('西房柜台与背后走道', (2.723, -2.154, 1.808), (-4.981, 4.828, 1.238), 0, 14)},
    'ENV010': {'open': ('双窑、上层连桥和回折梯', (-19, 8, 58), (0., 13.64, 4.71), 39.81, 0)},
    'ENV015': {'open': ('门前石坪、八柱与后柜', (19, -8, 53), (0, 9.51, 2.39), 32.1, 0)},
    'ENV017': {'open': ('回廊、花畦和配药间', (11, -6, 33), (-1.84, 9.55, 1.734), 36.7, 0)},
    'ENV021': {'open': ('谷口石桥、圆庭与东西两翼', (16,-28,158), (0,11,6.3), 113, 0),
               'heart': ('三叶厅与北庭', (-14,-12,66), (0,30.1,7.42), 35.5, 0),
               'sleep': ('西翼客舍与外梯', (8,-21,44), (-20.8,17.98,8.71), 26.84, 0)},
    'ENV022': {'open': ('五株主树、吊桥和双梯', (13,-31,142), (0,8,6.98), 136, 0),
               'heart': ('十二边环座与四门', (-16,-12,53), (0,15,9.21), 34.2, 0),
               'sleep': ('东楼起居与转向梯', (7,-8,45), (20,-5,8.9), 35.31, 0),
               'loft': ('北侧钟台、抄录所与两座吊桥', (0,-8,68), (0,29.75,10.4), 59, 0)},
    'ENV023': {'open': ('外门、独拱桥与上下城', (18,-3,241), (0,4,2.3), 174.1, 0),
               'heart': ('议事厅、六角石案与外阶', (-8,-13,65), (0,54,7.4), 51, 0),
               'sleep': ('工匠居所与外廊', (13,3,56), (-22.85,15.44,1.09), 37.1, 0)},
    'ENV024': {'open': ('木栅、坡街与四层院落', (8,-24,218), (0,-7,6), 208, 0),
               'heart': ('金穗厅柱阵与议席', (-9,-13,72), (0,39,14), 46.1, 0),
               'sleep': ('双哨、住家与长厩', (4,-19,79), (2,-46,1.45), 69.7, 0)},
    'ENV025': {'open': ('长墙、角堡与避难石窟', (9,-31,276), (7,-6,7), 197.8, 0),
               'heart': ('两级内院、角楼和主厅', (9,-12,74), (21,24.1,15.72), 56.1, 0),
               'sleep': ('营房、山廊与窟内卧席', (16,-14,107), (52.2,24,9.26), 82.8, 0)},
    'ENV026': {'open': ('七道城墙、四处穿岩路与石庭', (12,-58,857), (0,-106.4,31.8), 596, 0),
               'heart': ('树庭、钟塔和长厅', (13,-26,166), (0,1.7,74.13), 148.1, 0),
               'sleep': ('街屋、第一城门和东岗', (-12,-8,114), (0,-225,3.068), 94.7, 0),
               'garden': ('二环药草庭、五跨侧廊与静室', (5,-5,56), (186.46,20.4,13.4), 68, 0)},
}


def recipe(site):
    return json.loads(json.dumps(PLATES[site]))


def sha(path):
    with path.open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def configure(scene):
    import bpy
    scene.cycles.device = 'CPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use = dev.type == 'OPTIX'
            if dev.use:
                scene.cycles.device = 'GPU'
    except (TypeError, RuntimeError):
        pass
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 96
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1200
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5


def write_checkpoint(path,data):
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(path)


def generate(site, fast=False):
    import bpy
    import numpy as np
    from mathutils import Vector
    if site not in PLATES:
        raise ValueError(site)
    base = ROOT/'background'/site
    model = base/(site+'.blend')
    meta = base/'_internal'/'layout.json'
    layout = json.loads(meta.read_text(encoding='utf-8'))
    dest = ROOT.parent/'.cache/public_assets/cutaway'/site if fast else base/'_internal'/'plates'
    dest.mkdir(exist_ok=True, parents=True)
    desc = dict(blend=sha(model), layout=sha(meta), cameras=recipe(site), views=[])
    # Reuse an unchanged view only if its camera, model, plan and actual bytes still agree.
    previous = {}
    pending = dest/'in_progress.json'
    for report in (dest/'check.json',pending):
        if fast or not report.is_file():continue
        try:
            old = json.loads(report.read_text(encoding='utf8'))
            if all(old.get(k)==desc[k] for k in ('blend','layout')):
                previous.update({v['key']:v for v in old['views']
                    if v['file']==v['key']+'.jpg' and old['cameras'].get(v['key'])==desc['cameras'].get(v['key'])})
        except (KeyError, TypeError, ValueError):
            pass
    for key, (label, delta, target, scale, length) in PLATES[site].items():
        path = dest/(key+'.jpg')
        existing = previous.get(key)
        if existing and path.is_file() and existing.get('sha256')==sha(path):
            desc['views'].append(existing)
            print('STUDY',site,key,'unchanged',flush=True)
            continue
        bpy.ops.wm.open_mainfile(filepath=str(model), load_ui=False, use_scripts=False)
        scene = bpy.context.scene
        configure(scene)
        if fast:
            scene.render.resolution_x, scene.render.resolution_y = 600, 400
            scene.cycles.samples = 5
        if scale:
            for name in layout['structure']['cutaway']:
                bpy.data.collections[name].hide_render = True
            # Clean documentation lighting only. Every regular camera retains the model's original light.
            for obj in scene.objects:
                if obj.type == 'LIGHT' and obj.data.type == 'SUN':
                    obj.data.energy = min(2.51, obj.data.energy)
            bulb = bpy.data.lights.new('揭顶补光', 'AREA')
            bulb.energy = 5.6 * scale**2
            bulb.shape = 'DISK'
            bulb.size = scale*.85
            lamp = bpy.data.objects.new('揭顶补光', bulb)
            scene.collection.objects.link(lamp)
            lamp.location = Vector(target) + Vector((-scale*.163, -scale*.191, scale*.81))
            lamp.rotation_euler = (Vector(target)-lamp.location).to_track_quat('-Z', 'Y').to_euler()
        cam = bpy.data.objects.new(label, bpy.data.cameras.new(label))
        scene.collection.objects.link(cam)
        cam.location = Vector(target)+Vector(delta)
        cam.rotation_euler = (-Vector(delta)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.clip_end = max(500, Vector(delta).length + 2 * scale)
        if scale:
            cam.data.type = 'ORTHO'
            cam.data.ortho_scale = scale
        else:
            cam.data.lens = length
        scene.camera = cam
        path = dest/(key+'.jpg')
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(str(path), check_existing=False)
        image.colorspace_settings.name = 'Non-Color'
        pixels = np.empty(len(image.pixels), dtype=np.float32)
        image.pixels.foreach_get(pixels)
        luma = pixels.reshape(-1, 4)[:,:3] @ np.array([.2126, .7152, .0722])
        levels = [round(float(v), 3) for v in np.quantile(luma,[.01,.5,.99])]
        bpy.data.images.remove(image)
        if levels[2]-levels[0] < .15:
            raise ValueError(f'{site} {key} insufficient contrast')
        desc['views'].append(dict(key=key, file=path.name, title=label, sha256=sha(path), levels=levels))
        if not fast:write_checkpoint(pending,desc)
        print('STUDY',site,key,levels,flush=True)
    if desc['blend']!=sha(model) or desc['layout']!=sha(meta):
        raise ValueError('Scene changed during rendering')
    write_checkpoint(dest/'check.json',desc)
    if not fast:pending.unlink(missing_ok=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for site in args:
        if site!='--fast':
            generate(site, '--fast' in args)
