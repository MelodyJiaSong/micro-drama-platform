"""从封存的整栋工程提取实物网格。近景保留可编辑原件，各距离预览只保留简材。"""
import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V
from collections import defaultdict
from itertools import chain
p=Path(__file__).parent/sys.argv[sys.argv.index('--')+1]
out=p/'production_lod';out.mkdir(exist_ok=True)
def sha(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def palette(mat):
 if not mat:return (.20,.11,.06)
 if mat.use_nodes:
  for nd in mat.node_tree.nodes:
   if nd.type=='BSDF_PRINCIPLED':
    port=nd.inputs['Base Color']
    if not port.is_linked:return tuple(port.default_value[:3])
  for nd in mat.node_tree.nodes:
   if nd.type=='VALTORGB':
    cols=nd.color_ramp.elements
    return tuple(sum(e.color[i] for e in cols)/len(cols) for i in range(3))
 return tuple(mat.diffuse_color[:3])
def bounds(points):
 vv=list(zip(*points));return [[round(f(a),4)for a in vv]for f in (min,max)]
def collect(st):
 batches={level:defaultdict(lambda:[[],[]]) for level in range(1,4)}
 counts=[0]*4;roofs=[0]*4
 lookup={o.as_pointer():c.name for c in st.collection.children_recursive for o in c.objects}
 def street(g):
  return g.startswith(("05 ·","事件86 ·","事件87 ·")) or (g.startswith('inn · ') and not g.startswith(('inn · . 构架','inn · 双坡灰瓦','inn · 门额')))
 for o in st.objects:
  if o.type!='MESH' or o.hide_render:continue
  g=lookup.get(o.as_pointer()) or o.users_collection[0].name
  if g.startswith('逍 · 15'):continue # 光景延伸与背景树
  m=o.data;mat=o.active_material
  color=tuple(round(max(.005,min(i,1)),3)for i in palette(mat))
  verts=[tuple(o.matrix_world@v.co)for v in m.vertices]
  if len(verts)<3:continue
  lo,hi=bounds(verts)
  sizes=sorted(hi[i]-lo[i]for i in range(3))
  if sizes[2]<.04 or sizes[1]<.008:continue
  m.calc_loop_triangles()
  faces=[tuple(t.vertices) for t in m.loop_triangles]
  if not faces:continue
  levels=[]
  courtyard=street(g)
  skin=o.name.split('.')[0]=='檐瓦面' and g.startswith('inn · 双坡')
  trim=g.startswith(('inn · 门额','hall · 庭门','inn · 双坡灰瓦')) and sizes[2]>=.17 and sizes[1]>.022 and len(faces)<260
  if not courtyard and (sizes[2]>.075 or len(faces)<180):levels.append(1)
  if sizes[2]>.25 and sizes[1]>.025 and len(faces)<560 and (not courtyard or len(faces)<110 and sizes[2]>.40) and not g.startswith('实景细化') and not g.startswith('房间') and not (g.startswith('逍 · ')and g[4:6] in ('07','08','09','10','11','12','13','14','17','21','23')): levels.append(2)
  # The paired roof skins carry the uninterrupted silhouette of the upturned eaves.
  # Long tiles and their seams are retained on LOD1 only.
  if skin:
   levels=[1,2,3]
   assert len(faces)>1000 and sizes[2]>27
  else:
   outer=lo[0]<-13.67 or hi[0]>12.19 or lo[1]<-12.16 or hi[1]>5.68
   if not courtyard and (trim or (outer and sizes[2]>.53 and sizes[1]>.032 and len(faces)<=184)):
    levels.append(3)
   if trim and 2 not in levels:levels.append(2)
  if not levels:continue
  # 材质按集合分组，减少绘制次数
  for level in levels:
   if skin:roofs[level]+=1
   group=('屋面连续层' if skin else g if level==1 else g.split(' · ')[0])
   key=(group,color)
   v,f=batches[level][key];base=len(v)
   f.extend((base+i,base+j,base+k)for i,j,k in faces);v.extend(verts);counts[level]+=1
 print('ROOF',roofs,counts,flush=True)
 assert roofs[1:]==[2,2,2]
 return batches,counts
def export(k,level,batches,count):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene
 colors={}
 for (g,c),(v,f) in batches.items():
  mesh=bpy.data.meshes.new(g);mesh.from_pydata(v,[],f);mesh.validate();mesh.update()
  if c not in colors:
   mat=bpy.data.materials.new('简材');mat.diffuse_color=(*c,1);mat.roughness=.7;colors[c]=mat
  mesh.materials.append(colors[c]);o=bpy.data.objects.new(g,mesh);s.collection.objects.link(o)
 path=out/(k+'_LOD'+str(level)+'.glb')
 expected=bounds(chain.from_iterable(v for v,_ in batches.values()))
 tris=sum(len(o.data.polygons) for o in s.objects)
 assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_cameras=False,export_lights=False,export_yup=True,export_normals=True,export_texcoords=False,export_animations=False)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(path))
 s=bpy.context.scene
 obs=[o for o in s.objects if o.type=='MESH']
 imported=sum(len(o.data.polygons)for o in obs)
 measured=bounds(o.matrix_world@v.co for o in obs for v in o.data.vertices)
 err=max(abs(i-j)for a,b in zip(expected,measured)for i,j in zip(a,b))
 print('GLB',k,level,count,tris,imported,measured,err,flush=True)
 assert err<=.0003 and imported==tris and tris>200 and measured[1][2]>9 and measured[0][0]<-10 and measured[1][0]>13
 assert len([o for o in obs if o.name.startswith('屋面连续层')])>=1
 if level!=2:assert measured[0][1]>-16 and measured[0][0]>-16 and measured[1][0]<15 and measured[1][1]<8
 # Cast from above at both slopes, eaves and near-ridge positions after importing the glTF.
 dg=bpy.context.evaluated_depsgraph_get()
 readings=[]
 for x in (-14.27,-12.,-7.,-2.,2.,7.,11.,12.94):
  for sign in (-1,1):
   for delta in (.68,2.1,5.,7.44,9.8):
    y=-3.25+delta*sign
    ok,at,no,ix,ob,mat=s.ray_cast(dg,V((x,y,19)),V((0,0,-1)),distance=19)
    minZ=7.183+2.751*(1-delta/10.16)**1.625-.14
    assert ok and minZ<=at.z<=10.45,(level,x,y,minZ,at)
    readings.append(round(at.z,4))
 return dict(level=level,roofSamples=readings,sourceObjects=count,materials=len(colors),batches=len(obs),triangles=imported,bounds=measured,maxError=round(err,5),sha256=sha(path))
for k in sys.argv[sys.argv.index('--')+2:] or ('yuhang','yuhang_after'):
 project=p/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(project))
 batches,counts=collect(bpy.context.scene)
 rows=[export(k,i,batches[i],counts[i])for i in (1,2,3)]
 assert rows[0]['triangles']>rows[1]['triangles']>rows[2]['triangles']
 (out/(k+'.json')).write_text(json.dumps(dict(format='glTF 2.0',instance=k,blender=bpy.app.version_string,source=sha(project),levels=rows,limits='实物简材代理，供室内调度、街景和远景预演。室内版与远景版按主楼范围输出，街景版带相邻环境。各级保留两坡连续屋面，重新导入后逐级复测 80 个屋面位置。'),ensure_ascii=False,indent=2),'utf8')
