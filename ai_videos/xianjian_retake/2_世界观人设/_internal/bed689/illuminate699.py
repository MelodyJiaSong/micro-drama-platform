"""按余杭客栈写实定装纠正李大娘房地面、窗格投影、帐内反光。"""
import bpy
from mathutils import Vector as V
def tune(s):
 objects=[obj for obj in s.objects if obj.type=='MESH' and obj.name.split('.')[0]=='房中灰砖' and obj.location.z<.2]
 assert objects,'房中地面未找到'
 templates={}
 for ob in objects:
  for i,raw in enumerate(ob.data.materials):
   if raw is None or '青砖细砂'not in raw.name:continue
   if raw not in templates:
    m=raw.copy();m.name='大娘房 · 哑光旧砖'+str(len(templates))
    g=m.node_tree;bs=g.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.907
    bs.inputs['Specular IOR Level'].default_value=.084
    tone=bs.inputs['Base Color'].links[0].from_node
    assert tone.type=='MIX_RGB',tone.type
    tone.inputs[0].default_value=.435;tone.inputs[2].default_value=(.514,.536,.545,1.)
    templates[raw]=m
   ob.data.materials[i]=templates[raw]
 assert len(templates)>=5,len(templates)
 for o in s.objects:
  if o.type!='LIGHT' or o.library:continue
  name=o.name.split('.')[0]
  if name=='后院日光':
   o.data.energy=18100;o.data.shadow_soft_size=.068;o.data.spot_size=.705
   o.data.color=(1,.77,.51)
   o.rotation_euler=(V((2.45,5.85,1.645))-o.location).to_track_quat('-Z','Y').to_euler()
  if -2<o.location.x<7.08 and -.8<o.location.y<7.60 and .1<o.location.z<3.4:
   if name=='窗前软光':o.data.energy=161
   if name=='窗楣余光':o.data.energy=475
   if name=='床头回光':o.data.energy=105
   if name=='近门回光':o.data.energy=152
 light=bpy.data.lights.new('榻侧 · 纱帐漫反射','AREA');light.energy=31
 light.color=(1.,.811,.627);light.shape='RECTANGLE';light.size=1.042;light.size_y=.64
 a=bpy.data.objects.new('榻侧 · 纱帐漫反射',light)
 group=next(c for c in s.collection.children if c.name.startswith('房间 · sickbed'))
 group.objects.link(a)
 a.location=(5.192,3.42,1.658)
 a.rotation_euler=(V((5.901,4.575,1.132))-a.location).to_track_quat('-Z','Y').to_euler()
 print('RELIT ROOM',len(objects),len(templates),flush=True)

