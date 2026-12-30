"""按实景站位选择绕开晒衣杆的正向与能看见西舍正面的斜俯机位。"""
from pathlib import Path
import sys,bpy,math,json
from mathutils import Vector as V
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from setup_room import render
angles={
 'front':((4.592,-25.808,2.26),(2.616,-13.22,3.327),15.88),
 'wide':((10.3,-25.4,7.87),(4.3,-16.32,2.22),18.051),
 'reverse':((3.402,-11.74,1.79),(2.771,-23.85,1.35),15.919),
 'side':((-.37,-23.476,1.656),(4.59,-15.361,2.18),14.618)}
def tune(s,views):
 for o in s.objects:
  if o.type!='LIGHT':continue
  if o.name=='过廊窗影':
   o.location=(11.025,-20.264,7.829)
   o.rotation_euler=(V((2.81,-1.71,4.22))-o.location).to_track_quat('-Z','Y').to_euler()
   o.data.energy=11466;o.data.spot_blend=.748;o.data.spot_size=1.12
  if o.name=='井边反光':
   o.location.x=6.13
   o.rotation_euler=(V((7.52,-20.731,.355))-o.location).to_track_quat('-Z','Y').to_euler()
  if o.name=='院中回光':o.data.energy=1160
 for key,(eye,aim,f) in angles.items():
  cam=s.objects.get(views[key]['camera'])
  if cam:
   cam.location=eye;cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
   cam.data.lens=f;views[key].update(eye=list(eye),target=list(aim),lens=f)
if __name__=='__main__':
 v,*keys=sys.argv[sys.argv.index('--')+1:]
 d=R/v
 bpy.ops.wm.open_mainfile(filepath=str(d/'yuhang_689.blend'),use_scripts=False)
 views=json.loads((d/'yuhang_innviews.json').read_bytes())
 s=bpy.context.scene
 tune(s,views)
 render(s,views,d/'diagnostics/lens729',keys or list(angles),960,10)
