"""Blender: repair missing departure location keys on lipid transport markers."""
import bpy,json,hashlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;OUT=HERE/'v5'
IDS=['L01','L04','L11','L12','L13','L14','L15']
ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else IDS
original=hashlib.sha256((HERE/'render_v5.py').read_bytes()+(HERE/'sequence_v5.json').read_bytes()).hexdigest()
fix_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
for sid in ids:
 meta=json.loads((OUT/f'{sid}_render.json').read_text());assert meta['source_sha256']==original
 lens=40 if sid=='L04' else 46
 fp=hashlib.sha256((original+fix_sha+str(lens)).encode()).hexdigest()
 folder=OUT/'refined_motion'/sid;folder.mkdir(parents=True,exist_ok=True);stamp=folder/'source.sha256'
 if stamp.exists() and stamp.read_text()!=fp and any(folder.glob('*.png')):raise RuntimeError('Archive old motion correction frames before rerender')
 stamp.write_text(fp)
 bpy.ops.wm.open_mainfile(filepath=str(OUT/f'{sid}.blend'));sc=bpy.context.scene;sc.camera.data.lens=lens;sc.frame_set(meta['frames'])
 groups=[]
 if sid=='L01':groups=[('lipid added during apoB assembly',(-3,.1,.7),[i*.045 for i in range(14)],.25)]
 if sid=='L04':groups=[('released fatty acids',(.2,0,.8),[.25+.4*i/14 for i in range(14)],.25)]
 if sid=='L11':groups=[('cholesterol fate',(-2.5,0,0),[.05+g*.16+.35*i/6 for g in range(3) for i in range(6)],.25)]
 if sid=='L12':groups=[('cell lipids to apoA-I',(-1,0,.45),[.05+.4*i/12 for i in range(12)],.25)]
 if sid=='L13':groups=[('selective CE cargo transfer',(.1,0,1.2),[.28+.4*i/12 for i in range(12)],.25)]
 if sid=='L14':groups=[('CE from HDL',(-1.5,-.1,.2),[.1+.55*i/9 for i in range(9)],.25),('TG to HDL',(1.3,.2,-.3),[.1+.55*i/9 for i in range(9)],.25)]
 if sid=='L15':groups=[('ongoing cholesterol synthesis output',(.5,0,.5),[.02,.065,.11,.155,.2,.245,.29,.335,.38,.56,.75,.94],.28)]
 repaired=[]
 for prefix,start,times,travel in groups:
  objs=sorted((o for o in bpy.data.objects if o.name.startswith(prefix)),key=lambda o:o.name)
  assert len(objs)==len(times),(sid,prefix,len(objs),len(times))
  targets={o.name:tuple(o.location) for o in objs}
  for o,t in zip(objs,times):
   departure=1+round(t*(meta['frames']-1));arrival=1+round(min(1,t+travel)*(meta['frames']-1));target=targets[o.name]
   assert sum((a-b)**2 for a,b in zip(start,target))>.1
   for frame,loc in [(1,start),(departure,start),(arrival,target)]:
    o.location=loc;o.keyframe_insert(data_path='location',frame=frame)
   repaired.append({'object':o.name,'departure':departure,'arrival':arrival,'from':start,'to':target})
 for r in repaired:
  o=bpy.data.objects[r['object']];sc.frame_set(r['departure']);a=tuple(o.location);sc.frame_set(r['arrival']);b=tuple(o.location)
  assert sum((x-y)**2 for x,y in zip(a,b))>.1
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'{sid}.transport.blend'))
 for frame in range(1,meta['frames']+1):
  dest=folder/f'{frame:04d}.png'
  if dest.exists():continue
  sc.frame_set(frame);sc.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
 meta.update(reframe_source_file=Path(__file__).name,reframe_source_sha256=fix_sha,reframe_fingerprint=fp,camera_lens=lens,reason='为脂质搬运补齐出发位置关键帧，使载荷沿指定路径连续移动。',repaired_transport_keys=repaired)
 (folder/'render.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
