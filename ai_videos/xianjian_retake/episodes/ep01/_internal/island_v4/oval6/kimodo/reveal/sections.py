import bpy as b,json
from pathlib import Path
K=Path(__file__).parent
s=b.context.scene;b.context.preferences.filepaths.save_version=0
ed=json.loads((K/'ed.json').read_text('utf8'))
r=[];assert len(ed)==len(s.timeline_markers)==33
for i,(name,a,z)in enumerate([('A_pincer',1,8),('B_flank',9,14),('C_feint',15,21),('D_gust',22,25),('E_opening',26,33)]):
 start=round(ed[a-1]['t']*48)+1;end=round(ed[z-1]['end']*48)
 s.frame_start=start;s.frame_end=end;s.frame_set(start);s.render.filepath='//'+name+'/x'
 path=K/(name+'.blend')
 b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,copy=True)
 r.append([name,start,end])
for name,start,end in r:
 b.ops.wm.open_mainfile(filepath=str(K/(name+'.blend')),load_ui=False)
 s=b.context.scene;assert (s.frame_start,s.frame_end)==(start,end)
 assert s.camera.name=='Action coverage' and len(s.timeline_markers)==33
 s.frame_set(end)
(K/'chapters.json').write_text(json.dumps(r),'utf8')
print('checked',r)

