import bpy,sys,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
def digest(c):
 h=hashlib.sha256();verts=faces=0;lo=[1e6]*3;hi=[-1e6]*3
 allnames=[]
 for x in sorted(c.objects,key=lambda x:x.name):
  o=x.evaluated_get(dg)
  m=o.to_mesh()
  if not m:continue
  h.update(x.type.encode());allnames.append(x.name)
  for v in m.vertices:
   pt=o.matrix_world@v.co
   h.update(struct.pack('<fff',*pt))
   for i in range(3):
    lo[i]=min(lo[i],pt[i]);hi[i]=max(hi[i],pt[i])
  for fa in m.polygons:h.update(struct.pack('<'+'I'*len(fa.vertices),*fa.vertices))
  for mat in m.materials:
   if mat:h.update(mat.name.encode())
  verts+=len(m.vertices);faces+=len(m.polygons);o.to_mesh_clear()
 return {'shape':h.hexdigest(),'objects':len(c.objects),'vertices':verts,'faces':faces,'bounds':[lo,hi],'names':allnames}
def shape(n):
 x=bpy.data.objects[n].evaluated_get(dg);m=x.to_mesh()
 points=[x.matrix_world@v.co for v in m.vertices]
 result=[[fn(p[i]for p in points)for i in range(3)] for fn in (min,max)]
 x.to_mesh_clear();return result
q={n:digest(bpy.data.collections[n])for n in ('莲台护像 · 西','莲台护像 · 东')}
q['portal']={n:shape(n)for n in ['正门槛 · 立挺','正门槛 · 立挺.001','正门槛 · 石过梁','过梁下框.004','青褐石门匾','石径褐土','前廊侧墙','前廊侧墙.001']}
q['shader']={m.name:[(n.type,[(i.name,bool(i.is_linked))for i in n.inputs if i.name in ('Base Color','Normal','Roughness','Metallic')])for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']for m in bpy.data.materials if m.node_tree and m.name in ['月 · 石青大板','月 · 卵砾0','月 · 铜胎','月 · 黑青筒瓦']}
q['cam']={o.name:[tuple(o.matrix_world.translation),tuple(o.matrix_world.to_quaternion()@Vector((0.,0.,-1.))),o.data.lens,o.data.clip_start]for o in s.objects if o.type=='CAMERA'and ('gate'in o.name or 'morning'in o.name)}
p=Path(sys.argv[-1])
(p/'measured_mesh.json').write_text(json.dumps(q,ensure_ascii=False,indent=1),encoding='utf8')
print('CHECK',q['莲台护像 · 西']['shape'],q['莲台护像 · 东']['shape'],q['portal']['过梁下框.004'])