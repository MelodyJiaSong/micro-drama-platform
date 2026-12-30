import bpy,json,collections
from pathlib import Path
from mathutils.bvhtree import BVHTree
d=Path(__file__).resolve().parent
s=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
objects=json.loads((d/'bounds.json').read_text('utf8'))['objects']
def triangles(n):
    a=s.objects[n].evaluated_get(deps)
    m=a.to_mesh()
    m.calc_loop_triangles()
    coords=[a.matrix_world@v.co for v in m.vertices]
    tris=[list(t.vertices) for t in m.loop_triangles]
    a.to_mesh_clear()
    return BVHTree.FromPolygons(coords,tris,all_triangles=True),coords,tris
def overlap(a,b):
    l,h=a['bounds'];i,j=b['bounds']
    return all(l[k]<j[k] and i[k]<h[k] for k in range(3))
trees={k:v for k,v in objects.items() if k.startswith('枝干') and v['bounds'][0][2]<5.3 and not v['hidden']}
walls={k:v for k,v in objects.items() if 'collection' in v and not v['hidden'] and any('stonegate ·' in c for c in v['collection'])}
cache={}
hits=[]
for n,t in trees.items():
    for k,w in walls.items():
        if not overlap(t,w):continue
        if n not in cache:cache[n]=triangles(n)
        if k not in cache:cache[k]=triangles(k)
        pairs=cache[n][0].overlap(cache[k][0])
        if pairs:
            coords=[cache[n][1][q]for i,j in pairs for q in cache[n][2][i]]
            hits.append({'tree':n,'gate':k,'pairs':len(pairs),'triangle_bounds':[[round(op(v),4)for v in zip(*coords)] for op in (min,max)]})
(d/'intersections.json').write_text(json.dumps(hits,ensure_ascii=False,indent=1),'utf8')
print('pairs',len(hits),len(set(q['tree']for q in hits)))
for h in hits:
 if h['gate'].startswith(('正门 · 坡顶','门前西壁','门前东壁','外石墙','后护墙')):print(h)
print('done')
