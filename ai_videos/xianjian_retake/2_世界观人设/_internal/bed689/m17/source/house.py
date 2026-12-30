"""室内机位均在房间内，在实体墙面和楼板下放相机，禁止通过隐藏外墙看邻室。"""
from roomlib import *
def axes():
 groups={'lower':(-7.5,-4,0),'middle':(-7.5,0,3.6),'kitchen':(-7.5,4,0),'annex':(7.5,-4,0),'sickbed':(7.5,-4,3.6),'west':(-7.5,-4,3.6)}
 data={}
 for room,(cx,cy,floor)in groups.items():
  def local(x,y,z):return (cx+x*(1 if cx<0 else -1),cy+y,floor+z)
  # beds and stove occupy the far end opposite the doorway
  a={
   'front':(local(1.964,-.942,1.482),local(-1.34,.19,1.024),17.5),
   'reverse':(local(-1.039,1.583,1.472),local(1.38,-.493,1.061),16.23),
   'wide':(local(2.134,1.508,1.966),local(-1.15,-.41,.883),15.74),
   'side':(local(.095,-1.626,1.368),local(-.352,.217,.938),15.05),
   'plan':(local(0,0,2.912),local(0,0,0),26,7.68)}
  data[room]=a
 data['hall']={
  'front':((.367,-5.422,1.634),(-.318,2.324,1.615),17.17),
  'reverse':((-1.467,2.081,1.664),(.052,-4.845,1.252),17.47),
  'side':((4.531,-1.904,1.52),(-2.805,.362,1.349),18.73),
  'wide':((-3.211,-4.853,2.684),(.749,.453,1.671),13.82),
  'plan':((0,0,3.131),(0,0,.012),26,22.87)}
 data['loft']={
  'front':((4.272,-5.071,5.074),(4.215,1.227,4.812),19.18),
  'reverse':((4.238,5.274,5.088),(3.954,-2.627,4.724),18.5),
  'side':((2.874,-1.826,4.877),(5.619,-1.077,4.622),18.5),
  'wide':((-2.18,-2.10,6.75),(3.67,1.44,4.48),24.65),
  'plan':((.124,0,6.513),(.124,0,3.6),26,22.46)}
 return data
def calibrate(s,layout,after):
 from setup_room import cameras,view
 lib=bpy.data.collections.new('客栈 · 实地取景');s.collection.children.link(lib)
 for card,group in axes().items():
  for name,(a,b,l,*span)in group.items():
   key='warehouse_existing'
   cameras[key]=(list(V(a)-BASE),list(V(b)-BASE),l,*span)
   # both inherited and after-state prefixes have real cameras
   vals=[layout[card]['views'][name]['camera']]if card in layout else []
   prefix=('after_' if after else '')+card
   for prefix2 in (card,prefix):
    if prefix2+'_'+name in s.objects:vals.append(prefix2+'_'+name)
   if not vals:vals.append(prefix+'_'+name)
   for camera in dict.fromkeys(vals):
    data=view(s,key,camera,lib)
    if card in layout and layout[card]['views'][name]['camera']==camera:layout[card]['views'][name]=data
   if name=='front':
    for code in set((prefix,card)):
     if code in s.objects or code==prefix:view(s,key,code,lib)
 # adjust rooms behind the new wing, including the lower guest room vacated by the wood store
 lights=bpy.data.collections.new('客栈 · 门厅与侧厢回光');s.collection.children.link(lights)
 def add(name,pos,aim,power,size=1.52):
  lamp=bpy.data.lights.new(name=name,type="AREA");lamp.energy=power;lamp.color=(1,.893,.739);lamp.shape='DISK';lamp.size=size
  o=bpy.data.objects.new(name,lamp);lights.objects.link(o);o.location=pos;o.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()
 for name,x,y,base in [('一楼西',-7.5,-4,.0),('后厨',-7.5,4,.0),('一楼东',7.5,-4,.0),('西客房',-7.5,-4,3.60),('中房',-7.5,0,3.60),('婶婶卧房',7.5,-4,3.60)]:
  add(name+' · 左右散光',(x,y,3.075+base),(x,y,.7+base),62 if name!='一楼西'else 132,2.53)
  add(name+' · 门反射',(x*.73,y,2.068+base),(x,y,1.285+base),38,1.624)
 add('中庭 · 梁间天光',(.36,-1.63,6.721),(.6,0,.5),762,4.12)
 add('中庭 · 门向回光',(.15,-5.43,2.587),(0,2.358,1.3),308,2.12)
 add('廊道漫反射',(4.211,0,6.591),(4.18,0,3.564),79,1.62)
 add('床沿反射微光',tuple(coords((1.691,5.586,.067))),tuple(coords((2.116,5.524,.226))),.85,.205)
 bpy.context.view_layer.update()

