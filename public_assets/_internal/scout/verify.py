"""Bench checks against a newly re-opened Blender file. This is a digital scout, not a safety study."""
from __future__ import annotations

from hashlib import file_digest
import json
from math import ceil
import bpy
from mathutils import Vector


def sha(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def measured_cast(objects, deps):
    """Build a spatial index once for the many cross-sections of a large settlement.

    Use evaluated triangles (including bevels), in world space, on all visible meshes.
    A chunk's face ranges identify the first surface and its material after a ray hit.
    """
    from bisect import bisect_right
    from mathutils.bvhtree import BVHTree
    import numpy as np

    trees = []
    points, faces, names, ends = [], [], [], []

    def flush():
        if not faces:
            return
        tree = BVHTree.FromPolygons(points, faces, all_triangles=True)
        trees.append((tree, names.copy(), ends.copy()))
        points.clear()
        faces.clear()
        names.clear()
        ends.clear()

    for obj in objects:
        if obj.type != 'MESH' or not obj.visible_get():
            continue
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.data
        n = len(mesh.vertices)
        mesh.calc_loop_triangles()
        nt = len(mesh.loop_triangles)
        if not nt:
            continue
        world = np.asarray(evaluated.matrix_world, dtype=np.float32)
        pts = np.empty(n * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", pts)
        tris = np.empty(nt * 3, dtype=np.int32)
        mesh.loop_triangles.foreach_get("vertices", tris)
        faces.extend((tris.reshape(-1, 3) + len(points)).tolist())
        points.extend((pts.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]).tolist())
        names.append((obj.name, obj.active_material.get('类别')))
        ends.append(len(faces))
        if len(faces) >= 250000:
            flush()
    flush()
    if not trees:
        raise ValueError('No visible geometry for ray tests')

    def cast(a, b):
        origin = Vector(a)
        delta = Vector(b) - origin
        limit = delta.length
        if limit < .0001:
            return None
        direction = delta.normalized()
        hit = None
        for tree, arts, ranges in trees:
            point, normal, index, distance = tree.ray_cast(origin, direction, limit)
            if index is not None:
                name, surface = arts[bisect_right(ranges, index)]
                hit = name, point, distance, surface
                limit = distance
        return hit

    return cast


def inspect_scene(folder,key):
    model = folder/f'{key}.blend'
    plan = folder/'_internal/layout.json'
    layout=json.loads(plan.read_text(encoding='utf8'))
    bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    objects=scene.objects
    errors=[]
    report=dict(blend_sha256=sha(model),layout_sha256=sha(plan),errors=errors,objects=len(objects),
                blender=bpy.app.version_string,meshes=sum(o.type=='MESH' for o in objects),
                collections=[c.name for c in scene.collection.children],units='m',cameras=[],
                visibility=[],materials=len({o.active_material.name for o in objects if o.active_material}))
    if len(bpy.data.libraries) or any(im.type=='IMAGE' and im.source=='FILE' and im.filepath and not im.packed_file for im in bpy.data.images):
        errors.append('unpacked dependency')
    if scene.unit_settings.system!='METRIC' or scene.unit_settings.scale_length!=1:
        errors.append('units')
    if scene.get('编号')!=key or scene.get('布置指纹')!=report['layout_sha256']:
        errors.append('layout binding')
    if report['meshes']<15 or report['materials']<3:
        errors.append('missing geometry')
    for obj in objects:
        if obj.type=='MESH' and (not obj.active_material or not len(obj.data.polygons)):
            errors.append(f'missing material or geometry {obj.name}')
    total=len(layout['cameras'])
    if (total<5 or len([c for c in objects if c.type=='CAMERA'])!=total
            or len({tuple(c['eye']) for c in layout['cameras']})!=total):
        errors.append('cameras')
    def cast(a,b):
        delta=Vector(b)-Vector(a)
        if delta.length<.0001:
            return None
        ok,loc,norm,idx,obj,mat=scene.ray_cast(deps,Vector(a),delta.normalized(),distance=delta.length)
        return (obj.name,loc,(loc-Vector(a)).length,obj.active_material.get('类别')) if ok else None
    if layout.get('districts'):
        cast = measured_cast(objects, deps)
    for row in layout['cameras']:
        eye=Vector(row['eye'])
        target=Vector(row['target'])
        delta=target-eye
        key_cam=row['id']
        cam=next(o for o in objects if o.type=='CAMERA' and o.get('id')==key_cam)
        if (cam.location-eye).length>.001 or abs(cam.data.lens-row['lens'])>.001:
            errors.append('camera location or focal length '+key_cam)
        forward=cam.matrix_world.to_quaternion()@Vector((0,0,-1))
        if forward.dot(delta.normalized())<.99999:
            errors.append('camera aim '+key_cam)
        near=row.get('near',0.)
        if near and (abs(cam.data.clip_start-near)>.001 or near>=delta.length):
            errors.append('invalid clipping range '+key_cam)
        close=0
        for ray in cam.data.view_frame(scene=scene):
            ray=cam.matrix_world.to_quaternion()@ray.normalized()
            begin=eye+ray*(near/max(1e-6,forward.dot(ray)))
            close+=int(cast(begin,begin+ray*.24) is not None)
        first=cast(eye+near*forward,target)
        if first and near:
            first=(first[0],first[1],first[2]+near,first[3])
        if close or (first and first[2]<min(1.25,delta.length*.75)):
            errors.append(f'blocked camera {key_cam} near={close} first={first}')
        report['cameras'].append(dict(id=key_cam,near_obstructions=close,
            first_hit=first[0] if first else None,hit_m=round(first[2],3) if first else None,
            aim_distance=round(delta.length,3),aim_clear=first is None or delta.length-first[2]<.15))
    # Deliberate occlusion/reveal pairs, tested independently of photographic framing.
    for desc,p,q,should_see in layout['mask']:
        hit=cast(p,q)
        visible=hit is None
        report['visibility'].append(dict(label=desc,visible=visible,first_hit=hit[0] if hit else None))
        if visible!=should_see:
            errors.append(f'{desc} visibility {visible} {hit}')
    report['path']=walk(cast,layout['path'],errors)
    if 'structure' in layout:
        from structure import validate
        report['structure']=validate(layout,report,scene,cast,walk)
    if layout.get('scaleGuide'):
        from field_scale import check_scale
        report['scaleGuide']=check_scale(layout,scene,errors)
    return report


def walk(cast,points,errors):
    segments=[]
    profile=[]
    xs=[Vector(p) for p in points]
    for start,end in zip(xs,xs[1:]):
        delta=end-start
        lateral=Vector((-delta.y,delta.x,0)).normalized()
        steps=max(1,ceil(delta.length/.12))
        segments.append(round(delta.length,3))
        for i in range(steps+1):
            profile.append((start+delta*(i/steps),lateral))
    maxstep=0
    maxerr=0
    min_head=4.0
    ground=[]
    surfaces=set()
    for p,lat in profile:
        levels=[]
        for ofs in (-.3,0,.3):
            v=p+lat*ofs
            base=cast(v+Vector((0,0,.26)),v-Vector((0,0,.27)))
            if not base:
                errors.append(f'no support {v}')
                continue
            name,foot,_,kind=base
            if kind in {'water','foam','shallows'}:
                errors.append(f'water route {name} {v}')
            surfaces.add(kind)
            maxerr=max(maxerr,abs(foot.z-p.z))
            levels.append(foot.z)
            head=cast(foot+Vector((0,0,.025)),foot+Vector((0,0,4.01)))
            if head:
                min_head=min(min_head,head[1].z-foot.z)
                if head[1].z-foot.z<1.90:
                    errors.append(f'low clearance {v} {head[0]}')
        if len(levels)!=3:
            continue
        if max(levels)-min(levels)>.19:
            errors.append(f'crossfall {p} {levels}')
        found=Vector((p.x,p.y,levels[1]))
        if ground:
            step=abs(found.z-ground[-1].z)
            maxstep=max(maxstep,step)
            if step>.195:
                errors.append(f'high step {p} {step}')
        for z in (.22,.9,1.50,1.86):
            mid=found+Vector((0,0,z))
            obstruction=cast(mid-lat*.3,mid+lat*.3)
            if not obstruction and ground:
                obstruction=cast(ground[-1]+Vector((0,0,z)),mid)
            if obstruction:
                errors.append(f'sweep {z} at {p} hits {obstruction[0]}')
        ground.append(found)
    if maxerr>.19:
        errors.append(f'floor mismatch {maxerr}')
    return dict(n=len(ground),pitch_m=.12,length_m=round(sum(segments),2),
        test_width_m=.60,test_height_m=1.90,highest_step_m=round(maxstep,3),
        height_cap_m=4.,lowest_free_height_m=round(min_head,3),ground_tolerance_m=.19,
        max_ground_deviation_m=round(maxerr,3),materials=sorted(surfaces))
