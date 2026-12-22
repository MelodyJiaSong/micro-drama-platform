"""Blender correction: keep LDLR in a membrane-bound route during PCSK9 sorting."""
import bpy,math,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;OUT=HERE/'v5';SID='L17';LENS=42
original=hashlib.sha256((HERE/'render_v5.py').read_bytes()+(HERE/'sequence_v5.json').read_bytes()).hexdigest()
fix_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();fp=hashlib.sha256((original+fix_sha+str(LENS)).encode()).hexdigest()
meta=json.loads((OUT/f'{SID}_render.json').read_text());assert meta['source_sha256']==original
folder=OUT/'reframed'/SID;folder.mkdir(parents=True,exist_ok=True);stamp=folder/'source.sha256'
if stamp.exists() and stamp.read_text()!=fp and any(folder.glob('*.png')):raise RuntimeError('Archive old correction frames before rerender')
stamp.write_text(fp)
bpy.ops.wm.open_mainfile(filepath=str(OUT/f'{SID}.blend'));sc=bpy.context.scene;sc.camera.data.lens=LENS
root=bpy.data.objects['LDLR diverted to degradation'];mat=bpy.data.materials['functional transport trace']
for axis in range(3):
 curve=bpy.data.curves.new('membrane-bound LDLR route','CURVE');curve.dimensions='3D';curve.bevel_depth=.025;curve.bevel_resolution=2
 spline=curve.splines.new('POLY');spline.points.add(39)
 for i,p in enumerate(spline.points):
  a=i*math.tau/40;v=[.53*math.cos(a),.53*math.sin(a),0]
  if axis==1:v=[v[0],0,v[1]]
  if axis==2:v=[0,v[0],v[1]]
  p.co=(*v,1)
 spline.use_cyclic_u=True;ob=bpy.data.objects.new('transport membrane cutaway',curve);bpy.context.collection.objects.link(ob);ob.parent=root;ob.location=(0,0,.38);curve.materials.append(mat)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'{SID}.reframed.blend'))
for frame in range(1,meta['frames']+1):
 dest=folder/f'{frame:04d}.png'
 if dest.exists():continue
 sc.frame_set(frame);sc.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
meta.update(reframe_source_file=Path(__file__).name,reframe_source_sha256=fix_sha,reframe_fingerprint=fp,camera_lens=LENS,reason='受体转运沿包膜结构示意，避免画成胞质里游离的受体；保持PCSK9相关分选为功能模型。')
(folder/'render.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
