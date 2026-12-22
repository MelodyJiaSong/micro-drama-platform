"""Blender: widen selected saved scenes without changing their animation or old frames."""
import bpy,json,hashlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;OUT=HERE/'v5'
LENSES={'L04':40,'L06':36,'L07':39,'L08':36,'L10':46}
ids=sys.argv[sys.argv.index('--')+1:] or list(LENSES)
original=hashlib.sha256((HERE/'render_v5.py').read_bytes()+(HERE/'sequence_v5.json').read_bytes()).hexdigest()
fix_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
for sid in ids:
 lens=LENSES[sid];meta=json.loads((OUT/f'{sid}_render.json').read_text())
 assert meta['source_sha256']==original
 folder=OUT/'reframed'/sid;folder.mkdir(parents=True,exist_ok=True)
 fp=hashlib.sha256((original+fix_sha+str(lens)).encode()).hexdigest();stamp=folder/'source.sha256'
 if stamp.exists() and stamp.read_text()!=fp and any(folder.glob('*.png')):raise RuntimeError('Reframe source changed; archive frames before retry')
 stamp.write_text(fp)
 bpy.ops.wm.open_mainfile(filepath=str(OUT/f'{sid}.blend'));sc=bpy.context.scene;sc.camera.data.lens=lens
 if sid in ('L06','L10'):
  gold=bpy.data.materials['cholesterol / amber'];tg=bpy.data.materials['triglyceride / warm orange']
  cargos=sorted((o for o in bpy.data.objects if 'neutral lipid cargo' in o.name),key=lambda o:o.name)
  for i,o in enumerate(cargos):
   o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(tg if i%4==0 else gold)
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'{sid}.reframed.blend'))
 for frame in range(1,meta['frames']+1):
  dest=folder/f'{frame:04d}.png'
  if dest.exists():continue
  sc.frame_set(frame);sc.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
 meta.update(reframe_source_sha256=fix_sha,reframe_fingerprint=fp,camera_lens=lens,reason='修复边缘裁切；LDL剖面改为胆固醇酯为主的载荷配色，颜色与数量不表示真实比例。',ldl_core_corrected=sid in ('L06','L10'))
 (folder/'render.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
