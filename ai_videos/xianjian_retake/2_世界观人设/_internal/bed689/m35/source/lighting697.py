"""实景光。减少假顶漫射泛光，太阳在东侧经真窗格投影到脚下。只调大堂和回廊。"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from roomlib import *
def relight(scene):
 from courtdetail694 import age
 ratios={'大堂天光':.214,'楼上反光':.31,'转角天光':.49,'红扇反光':.31,'廊外日光':.667,
 '门廊回光':.574,'东座窗光':.432,'柜面回光':.557,'楼梯散光':.525,'柴门落光':.452,
 '侧边采光':.36,'楣间返光':.435,'斜过栏杆的晨光':.19,'廊内侧光':.25,'木梯侧光':.24,'东面斜阳':.87}
 used=set()
 for o in scene.objects:
  stem=o.name.split('.')[0]
  if o.type=='LIGHT' and stem in ratios:
   o.data.energy*=ratios[stem];used.add(stem)
   if stem=='东面斜阳':
    o.location=(17.346,-9.72,8.582)
    o.rotation_euler=(V((4.623,-6.113,.141))-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.spot_size=1.256;o.data.shadow_soft_size=.089
  if o.type=='MESH' and stem=='透色绵纸' and o.location.x>12.38 and o.location.y< -1.19:
   o.visible_shadow=False
 # Light through the eastern lattice. Lower paper is translucent to the transmitted beam.
 for m in list(bpy.data.materials):
  if '青砖细砂' in m.name:
   age(m,'stone')
   bs=m.node_tree.nodes.get('Principled BSDF')
   t=m.node_tree;n=t.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.location=(299,403)
   n.inputs[0].default_value=.705;n.inputs[2].default_value=(.214,.262,.299,1)
   t.links.new(bs.inputs['Base Color'].links[0].from_socket,n.inputs[1])
   t.links.new(n.outputs[0],bs.inputs['Base Color'])
   bs.inputs['Specular IOR Level'].default_value=.291
   bs.inputs['Roughness'].default_value=.792
 print('LIT',sorted(used),flush=True)
 def spot(name,eye,focus,energy,aperture,width):
  lamp=bpy.data.lights.new(name,'SPOT');lamp.color=(1,.79,.544)
  lamp.energy=energy;lamp.shadow_soft_size=aperture;lamp.spot_size=width;lamp.spot_blend=.55
  layer=next((c for c in scene.collection.children if c.name.startswith("房间 · hall")),scene.collection)
  ob=bpy.data.objects.new(name,lamp);layer.objects.link(ob)
  ob.location=eye;ob.rotation_euler=(V(focus)-V(eye)).to_track_quat('-Z','Y').to_euler()
 spot('下层东窗斜阳',(18.094,-10.025,4.38),(6.341,-6.371,.311),22736,.065,.936)
 spot('东窗格落影',(18.041,-6.92,3.913),(8.265,-4.139,.393),9323,.084,.791)
 spot('过廊窗影',(10.089,-16.962,7.376),(4.464,-1.427,3.965),31635,.126,.836)
 scene['大堂光线']='东面与南面格窗侧逆光，青砖比墙面略冷。楼梯和账台适度补光。勘景色光供流程选机，出片使用实拍质感定装。'
axes={
 'hall_front':((3.408,-11.507,1.584),(2.505,-2.811,2.782),13.682),
 'hall_reverse':((4.21,-2.223,1.683),(3.131,-11.814,1.736),16.114),
 'hall_corner':((-1.477,-1.077,1.624),(-3.997,-7.41,1.294),20.821),
 'hall_port':((-4.458,-8.493,1.673),(-10.517,-8.341,1.362),23.593),
 'hall_ledgerfoot':((-1.159,-9.457,.469),(-4.823,-10.093,.638),25.318),
 'hall_ledgerout':((-4.381,-11.321,1.704),(-4.817,-7.513,.883),22.77),
 'loft_fromdoor':((1.124,-8.493,5.581),(.88,-.765,4.589),13.535),
}
def scout(v,k,*args):
 from setup_room import render
 d=Path(__file__).parent/v;file=d/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.context.scene
 relight(s)
 src={};cameras=[]
 for nm in args:
  o=s.objects.get(nm)
  if nm in axes:
   if not o:
    o=bpy.data.objects.new(nm,bpy.data.cameras.new(nm));s.collection.objects.link(o)
   at,to,mm=axes[nm];o.data.lens=mm;o.location=at;o.rotation_euler=(V(to)-V(at)).to_track_quat('-Z','Y').to_euler()
   o.data.clip_start=.027
  src[nm]=dict(camera=o.name);cameras.append(nm)
 bpy.context.view_layer.update()
 render(s,src,d/'inspection'/'light697b',cameras,846,7)
if __name__=='__main__':scout(*sys.argv[sys.argv.index('--')+1:])
