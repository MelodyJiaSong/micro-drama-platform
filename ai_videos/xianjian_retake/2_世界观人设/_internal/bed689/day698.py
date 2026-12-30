"""大堂实景的东窗投影和靠墙细节。每次均直接由三维几何着色。"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from roomlib import *
import lighting697
def light(s):
 for nm,eye,focus,pwr,sz,width in [
  ('下层东窗斜阳',(15.36,-9.932,2.91),(5.977,-7.324,.091),42460,.017,1.277),
  ('东窗格落影',(15.38,-5.637,2.918),(6.254,-3.196,.109),24839,.023,.998),
  ('东面斜阳',(15.779,-8.978,7.27),(3.035,-5.673,.312),58514,.031,1.212),
  ('过廊窗影',(9.171,-14.772,6.379),(3.667,-1.021,2.59),18142,.071,.91)]:
  o=next(t for t in s.objects if t.type=='LIGHT' and t.name.split('.')[0]==nm)
  assert o.data.type=='SPOT'
  o.location=eye;o.rotation_euler=(V(focus)-V(eye)).to_track_quat('-Z','Y').to_euler()
  a=o.data;a.energy=pwr;a.shadow_soft_size=sz;a.spot_size=width;a.spot_blend=.55;a.color=(1,.845,.68)
 for o in s.objects:
  if o.type=='LIGHT' and o.name.split('.')[0] in ('大堂天光','转角天光','柴门落光'):
   o.data.energy*=.84
  if o.type=='MESH' and o.name.startswith('透色绵纸')and o.location.x>12.38 and o.location.y< -1.19:
   o.visible_shadow=False
 s['实景追光']='东窗进光，偏向北。地砖、柜面和楼梯上的影子来自模型本身的窗棂与灯光。'
def point(s,nm,prefix=''):
 o=s.objects[prefix+nm];eye,at,mm=lighting697.axes[nm]
 o.location=eye;o.rotation_euler=(V(at)-V(eye)).to_track_quat('-Z','Y').to_euler();o.data.lens=mm;o.data.clip_start=.027
 return o
def test(v,k,*names):
 from setup_room import render
 d=Path(__file__).parent/v;file=d/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(file))
 s=bpy.context.scene;light(s)
 src={}
 for nm in names:
  if nm in lighting697.axes:point(s,nm)
  src[nm]=dict(camera=nm)
 bpy.context.view_layer.update()
 render(s,src,d/'inspection'/'day698',list(src),968,10)
if __name__=='__main__':test(*sys.argv[sys.argv.index('--')+1:])

