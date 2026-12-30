"""Run with Blender background --factory-startup --python-exit-code 1 --python <this> -- ENV001 [ENV002 ...].
Only the selected instance packages are updated. Use --check to re-open the selected originals.
"""
from __future__ import annotations

from collections import defaultdict
from importlib import import_module
from pathlib import Path
import json
import sys
import tempfile
import struct

import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from blocks import Stage
from verify import inspect_scene,sha

ROOT=HERE.parents[1]
PENDING=ROOT.parent/'.cache/public_assets/scout'


def write(path,payload):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write_preview(path,cutaway=(),individual=()):
    parts=defaultdict(lambda:([],[]))
    colors={}
    scene=bpy.context.scene
    for obj in scene.objects:
        if obj.type!='MESH' or obj.hide_render or obj.get('微细叶面'):
            continue
        mat=obj.active_material
        roof=next((cutaway.index(c.name) for c in obj.users_collection if c.name in cutaway),None)
        prefix='CUT_' if roof is not None else ''
        if roof in individual:prefix+=f'LAYER{roof}_'
        name=prefix+mat.name
        colors[name]=(tuple(mat.diffuse_color),mat.roughness,mat.metallic,mat.get('类别'))
        pts,faces=parts[name]
        offset=len(pts)
        world=obj.matrix_world.copy()
        pts.extend([tuple(world@v.co) for v in obj.data.vertices])
        faces.extend([tuple(i+offset for i in p.vertices) for p in obj.data.polygons])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for label,(verts,faces) in parts.items():
        mesh=bpy.data.meshes.new(label)
        mesh.from_pydata(verts,[],faces)
        mesh.update()
        mat=bpy.data.materials.new(label)
        col,rough,metal,category=colors[label]
        mat.diffuse_color=col
        mat.roughness=rough
        mat.metallic=metal
        if not mat.node_tree:
            mat.use_nodes=True
        bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value=col
        bsdf.inputs['Roughness'].default_value=rough
        bsdf.inputs['Metallic'].default_value=metal
        # Keep non-roof glass translucent in the browser. The cutaway makes only CUT_ parts invisible.
        if category in {'glaze','nebula'} and not label.startswith('CUT_'):
            mat.surface_render_method='BLENDED'
            bsdf.inputs['Alpha'].default_value=.236 if category=='glaze' else .578
        if category in {'amber','fire'}:
            bsdf.inputs['Emission Color'].default_value=col
            bsdf.inputs['Emission Strength'].default_value=.8
        mesh.materials.append(mat)
        obj=bpy.data.objects.new(label,mesh)
        bpy.context.scene.collection.objects.link(obj)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_cameras=False,export_lights=False,
                             export_materials='EXPORT',export_image_format='NONE',export_yup=True)
    print('preview',path.name,len(parts),'batches')


def check_preview(path):
    with path.open('rb') as f:
        magic,version,size,jsonsize,chunk=struct.unpack('<4sIII4s',f.read(20))
        if magic!=b'glTF' or version!=2 or size!=path.stat().st_size or chunk!=b'JSON':
            raise ValueError(path)
        gltf=json.loads(f.read(jsonsize))
        if any('uri' in b for b in gltf.get('buffers',[])) or gltf.get('images'):
            raise ValueError('External dependency in '+str(path))
        triangles=sum(gltf['accessors'][pr['indices']]['count']//3 for row in gltf['meshes'] for pr in row['primitives'])
        colors={tuple(m.get('pbrMetallicRoughness',{}).get('baseColorFactor',[])) for m in gltf['materials']}
        if triangles<100 or len(colors)<3:
            raise ValueError('Incomplete preview: '+str(path))
        result=dict(sha256=sha(path),materials=len(gltf['materials']),triangles=triangles,size_bytes=size)
        cuts=[m['name'] for m in gltf['materials'] if m['name'].startswith('CUT_')]
        if cuts:result['cut_materials']=sorted(cuts)
        if proof:=gltf['asset'].get('extras',{}).get('shelter'):
            from shelter import geom,Model,ALGORITHM
            if (proof.get('version')!=ALGORITHM or proof.get('geometry')!=geom(Model(path))
                or proof.get('triangles')!=triangles
                or proof.get('max_normal_error',1)>.000021
                or any('COLOR_0' not in p['attributes'] for m in gltf['meshes'] for p in m['primitives'])):
                raise ValueError('Invalid shaded GLB '+str(path))
            result['shelter']=proof
        return result


def draft(site,folder,design,recipe):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    s=Stage(site,design['name'])
    recipe(s)
    layout=s.layout
    if 'structure' in layout:
        from field_scale import add_scale
        add_scale(s)
    if not layout['anchors'] or not layout['ports'] or len(layout['path'])<2:
        raise ValueError(f'Incomplete location {site}')
    layout['id']=site
    layout['state']=design['state']
    plan=folder/'_internal/layout.json'
    write(plan,layout)
    scene['编号']=site
    scene['布置指纹']=sha(plan)
    scene['基准']=layout['origin']
    scene['状态']=design['state']
    scene['尺度']=design['scale']
    scene['用途']='跨剧场地设计 · 室内外连续建模' if 'structure' in layout else '独立场景勘察 · 供镜头、尺度与走位规划'
    notes=bpy.data.texts.new('使用与接景.txt')
    notes.write('\n'.join([site+'  '+design['name'],design['summary'],design['state'],layout['origin'],
                 '单位 m  +X 东  +Y 北  +Z 上',design['route'],design['scale'],design['look'],design['light'],
                 *design['anchors'],design['avoid'],'机位按正向、反向、侧向、广角、俯视保存，供规划构图。',
                 '模型和照片有细节差异。近景道具、边界外建筑及运动功能按剧集另定。',
                 *[f"{p['name']}  {p['xyz']}  {p['note']}" for p in layout['ports']]]))
    if site_info:=layout.get('structure'):
        notes.write('\n\n'+site_info['building']+'  '+site_info['instance']+'\n')
        for r in site_info['rooms']:
            notes.write(f"\n{r['name']}  {r['features']}  机位 {' / '.join(r['views'])}")
        for door in site_info['links']:
            notes.write(f"\n{door['name']}  {door['fromRoom']} → {door['toRoom']}  {door['width']} × {door['height']} m")
        notes.write('\n\n剖开时隐藏以下集合\n'+'\n'.join(site_info['cutaway'])+'\n\n'+'\n'.join(site_info['notes']))
    if layout.get('scaleGuide'):
        notes.write('\n\n'+scene['静态校核']+'\n比例替身高 1.70 m，按 0.60 × 1.90 m 的空间包络检查。只验证静态位置和通行。')
    x0,y0,x1,y1=layout['bounds']
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.type='SOLID'
                space.shading.color_type='MATERIAL'
                space.shading.show_cavity=True
                space.shading.cavity_type='WORLD'
                space.overlay.show_overlays=False
                space.region_3d.view_distance=max(x1-x0,y1-y0)*.8
                space.region_3d.view_location=((x0+x1)/2,(y0+y1)/2,layout['path'][0][2]+1.4)
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=13
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(site+'.blend')),compress=True)


def verify(folder,site,design,existing=False):
    report=inspect_scene(folder,site)
    report['design_sha256']=sha(design)
    if report['errors']:
        print(site,len(report['errors']),'issues',*report['errors'][:10],sep='\n')
        if not existing:
            write(PENDING/(site+'-last-failure.json'),report)
        raise ValueError('Resolve geometry before publishing '+site)
    web=folder/(site+'.glb')
    if not existing:
        layout=read(folder/'_internal/layout.json')
        layers=layout.get('structure',{}).get('cutaway',[])
        separate={i for c in layout['cameras'] for i in c.get('hideLayers',[])}
        if separate-set(range(len(layers))):raise ValueError('Camera cutaway collection is missing')
        write_preview(web,layers,separate)
    report['preview']=check_preview(web)
    if 'structure' in report and not report['preview'].get('cut_materials'):
        raise ValueError(f'{site} roof cannot be removed')
    audit=folder/'_internal/geometry_check.json'
    if existing:
        old=read(audit)
        if report!=old:
            raise ValueError('Stale checks '+site+' '+str([k for k in report if old.get(k)!=report[k]]))
    else:
        write(audit,report)
    print('OK',site,report['meshes'],'meshes',report['path'],'sightlines',
          [(c['id'],c['first_hit']) for c in report['cameras'] if not c['aim_clear']],flush=True)


def run(site,check=False):
    if not (site.startswith('ENV') and len(site)==6 and site[3:].isdigit()):
        raise ValueError(site)
    out=ROOT/'background'/site
    design=out/'_internal/design.json'
    if check:
        verify(out,site,design,True)
        return
    old=out/'_internal/geometry_check.json'
    if old.exists():
        audit=read(old)
        for path,hash0 in [(out/(site+'.blend'),audit['blend_sha256']), (out/(site+'.glb'),audit['preview']['sha256']),
                           (out/'_internal/layout.json',audit['layout_sha256'])]:
            if path.exists() and sha(path)!=hash0:
                raise ValueError(f'Preserve manual edits in {path}')
    elif any((out/name).exists() for name in [site+'.blend',site+'.glb','_internal/layout.json']):
        raise ValueError('Unregistered project exists: '+site)
    PENDING.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=site+'-',dir=PENDING) as tmp:
        folder=Path(tmp)
        recipe=import_module(site.lower()).build
        draft(site,folder,read(design),recipe)
        verify(folder,site,design)
        for name in (site+'.blend',site+'.glb','_internal/layout.json','_internal/geometry_check.json'):
            (folder/name).replace(out/name)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    sites=[s for s in args if s!='--check']
    if not sites:
        raise ValueError('Select one or more environment instance IDs')
    for site in sites:
        run(site,'--check' in args)
