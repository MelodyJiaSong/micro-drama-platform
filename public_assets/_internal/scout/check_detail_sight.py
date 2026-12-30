"""Sample the first solid surfaces in a proposed Blender view. Intended as a pointer for visual inspection.

blender -b --factory-startup -t 2 --python-exit-code 1 -P public_assets/_internal/scout/check_detail_sight.py -- ENV024
The whole linked assembly stays in the test. The only optional exclusions are the roof groups in each camera plan.
Glass, water and alpha-cut leaves count as surfaces. A low count is a prompt to inspect, never an automatic grading.
"""
from __future__ import annotations
from collections import Counter
import json
from math import degrees
from pathlib import Path
import sys

HERE=Path(__file__).resolve()
sys.path.insert(0,str(HERE.parent))
from detail_views import load,read,require,save,sha
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy
import numpy as np


def objects(scene):
    """Map every physical object to its single source group and leaf-most wrapper."""
    assigned=set()
    for g in bpy.data.collections:
        if g.library or 'space' not in g:
            continue
        for source in g.children:
            if not source.library and 'space' in source:continue
            name=source.get('source_group',source.name)
            for ob in source.objects:
                if ob.type!='MESH' or not ob.library or ob.hide_render or source.hide_render:continue
                require(ob not in assigned,'重复归属 '+ob.name)
                assigned.add(ob)
                yield ob,g['space'],name
    for ob in scene.objects:
        if ob.type=='MESH' and not ob.hide_render and ob not in assigned:
            if any(c.hide_render for c in ob.users_collection):continue
            yield ob,'global','global'


def sampler(scene):
    deps=bpy.context.evaluated_depsgraph_get()
    rows=list(objects(scene))
    lo,hi,groups=[],[],{}
    for n,(ob,owner,group) in enumerate(rows):
        world=ob.matrix_world
        corners=[world@Vector(pt) for pt in ob.bound_box]
        lo.append([min(p[k] for p in corners)-.001 for k in range(3)])
        hi.append([max(p[k] for p in corners)+.001 for k in range(3)])
        groups.setdefault(group,[]).append(n)
    low=np.array(lo);high=np.array(hi)
    routes={}

    def trace(start,direction,masked):
        # Vectorize the broad phase. Build just the local triangle trees reached by the rays.
        origin=np.array(start)
        unit=np.array(direction)
        unit[np.abs(unit)<1.e-10]=1.e-10
        back=(low-origin)/unit
        front=(high-origin)/unit
        enter=np.maximum(np.minimum(front,back).max(axis=1),0)
        leave=np.maximum(front,back).min(axis=1)
        possible=np.flatnonzero((enter<=leave)&(~masked))
        winner=3200.
        first=None
        for n in possible[np.argsort(enter[possible])]:
            if enter[n]>=winner:break
            ob,owner,_group=rows[n]
            if ob not in routes:
                mat=ob.matrix_world.copy()
                routes[ob]=mat,mat.inverted_safe(),BVHTree.FromObject(ob,deps)
            mat,inv,bvh=routes[ob]
            point,_,_,_=bvh.ray_cast(inv@start,(inv.to_3x3()@direction).normalized())
            if point is None:continue
            distance=(mat@point-start).length
            if distance<winner:
                winner=distance;first=(owner,ob.name,round(winner,3))
        return first or ('sky','',None)

    def sample(row):
        eye=Vector(row['eye'])
        axis=(Vector(row['target'])-eye).normalized()
        orient=axis.to_track_quat('-Z','Y')
        right=orient@Vector((1,0,0));up=orient@Vector((0,1,0))
        mask=np.zeros(len(rows),dtype=bool)
        for name in row.get('cut',[]):
            require(name in groups,'找不到揭顶组 '+name)
            mask[groups[name]]=True
        width=row.get('width') or 36./row['lens']
        count=Counter()
        middle=None;near=0;total=0
        for y in range(-4,5):
            for x in range(-8,9):
                offset=(right*(x/17)+up*(y/9)*.5625)*width
                if row.get('width'):ray,origin=axis,eye+offset
                else:ray,origin=(axis+offset).normalized(),eye
                result=trace(origin+ray*.042,ray,mask)
                if x==y==0:middle=result
                if result[2] is not None and result[2]<.25:near+=1
                count[result[0]]+=1;total+=1
        return dict(centre=middle,samples=total,near=near,target=count[row['space']],hits=dict(count.most_common()))
    return sample


def check(site,keys):
    model,layout,plan,dest,audit,record=load(site,False)
    folder=dest.parent
    ident=folder.name
    assembly=folder/(ident+'.blend')
    graph=read(folder/(ident+'_spaces.json'))
    require(graph['assembly']==sha(assembly) and graph['base']==record['binding']['base'],site)
    bpy.ops.wm.open_mainfile(filepath=str(assembly),load_ui=False,use_scripts=False)
    scene=next(s for s in bpy.data.scenes if s.get('state')=='normal')
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    take=sampler(scene)
    data=dict(base=graph['base'],assembly=graph['assembly'],worker=sha(HERE),
              plan=sha(folder/'_internal/detail_plan.json'),views={})
    for key,row in plan.items():
        if keys and key not in keys:continue
        stats=data['views'][key]=take(row)
        print('RAYS',site,key,stats['target'],stats['near'],*stats['centre'],flush=True)
    if not keys:
        save(folder/'_internal/detail_geometry.json',data)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    check(args[0],args[1:])
