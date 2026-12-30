import bpy as b,numpy as np,json
from pathlib import Path
F=Path(__file__).parent/'oval6/flow48';c=json.loads((F/'parts.json').read_text('utf8'));gold=np.load(F/'gold.npy')
exec('def state():'+(F.parents[1]/'groveparts.py').read_text('utf8').split('def state():')[1].split('baseline=[]')[0])
m=[]
for j,r in enumerate(c):
 b.ops.wm.open_mainfile(filepath=str(F/'shots'/r['file']),load_ui=False)
 sc=b.context.scene;assert sc.frame_start==1 and sc.frame_end==r['length']and sc.render.fps==48
 assert sc['master_frame_start']==r['start']and sc['master_frame_end']==r['end']
 assert not any(x.filepath and not x.packed_file for x in b.data.images if x.type=='IMAGE')
 for z,fr in enumerate(r['points']):
  sc.frame_set(fr);w=state()
  m.append(float(abs(w-gold[j*5+z]).max()))
  assert m[-1]<.00005
 print(j+1,max(m),flush=True)
(F/'reopen.json').write_text(json.dumps(dict(checked=len(c),samplePoints=len(m),error=max(m))))
