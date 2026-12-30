from code import *
d=Path(__file__).resolve().parents[4]/'2_世界观人设/_internal/stages'
edit(d/'refine04.py',(' def aim',''' for key,h in colors.items():
  if not bpy.data.materials.get(key):
   m=bpy.data.materials.new(key);m.diffuse_color=tuple((i/255)**2.2 for i in bytes.fromhex(h))+(1,);texture(m)
 def aim'''),(" if base=='shuiyue':",""" if base=='yuhang':
  aim('loft',(3.67,1.44,4.48),27,(-5.85,-3.54,2.27))
  if 'annex' in report:aim('annex',(7.56,-3.95,1.21),28,(-1.38,-2.84,1.21))
 if base=='shuiyue':
  if 'stonegate' in report:
   aim('stonegate',(0,-14.89,1.95),29,(-3.21,-10.69,3.54))
   aim('hallway',(0,-9.24,1.42),24,(-.24,-5.84,1.34))"""))
edit(d/'views04.py',('    o.hide_render=hide','''    if name=='loft' and role=='wide' and o.location.z>3.68 and o.location.x<2.96 and '·' not in n:hide=True
    if name in ('hallway','stonegate','morning','palace','palacereverse') and role=='wide' and n.startswith(('柱','门柱','门楣','横梁','框','门匾')) and v.dot(p)>r*.65:hide=True
    o.hide_render=hide'''))

