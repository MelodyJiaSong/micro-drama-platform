from base109 import *
source=(O/'stage.py').read_text('utf8').split("if 'test' in sys.argv:")[0]
source=source.replace('base=groundlines(hip,.005)','base=groundlines(hip,.005);base[:,2]+=h["air"];base[:,0]-=h["air"]*.31').replace('source_pose=json.loads((D.parent/\'action107/take.json\').read_text(\'utf8\'))[\'frames\']','').replace("np.array([f['ms'][k]['leap'] for f in source_pose])","np.zeros(N)").replace("cam=b.data.cameras.new",(W/'wind109.txt').read_text('utf8')+"\ncam=b.data.cameras.new")
source=source.replace('s.render.resolution_x=1536;s.render.resolution_y=864','s.render.resolution_x=1280;s.render.resolution_y=720').replace("s.frame_set(1)","s.frame_set(1)")
source=source.replace("base[:,0]-=h['air']*.31","base[:,0]-=h['air']*.31; base[70:151,0]-=.135*np.sin(np.linspace(0,math.pi,81));base[:,2]=floor(base[:,0])+.005+h['air']")
source+="""
for review in [False,True]:
 proxy.hide_render=not review
 folder=D/('wind' if review else 'clean');folder.mkdir(exist_ok=True)
 s.render.filepath=str(folder/'####')
 s.frame_start=1;s.frame_end=155 if review else N
 if 'sample' in sys.argv:
  for n in ([1,33,54,63,81,90,102,123,148] if review else [68,85,127,153,179,205,210,222,228,236,242,249,253,255,260,266,288,301,328,359]):
   s.frame_set(n+1);s.render.filepath=str(folder/('%04d.jpg'%(n+1)));b.ops.render.render(write_still=True)
 else:
  b.ops.render.render(animation=True)
"""
(G/'stage.py').write_text(source,encoding='utf8')

