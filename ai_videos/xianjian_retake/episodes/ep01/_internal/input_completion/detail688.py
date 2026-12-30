import bpy,math,json,random
from mathutils import Vector
from pathlib import Path
root=Path.cwd();d=root/'ai_videos/xianjian_retake';lib=d/'2_世界观人设/_internal/instances'
reg=json.loads((d/'_internal/asset_registry.json').read_bytes())
assets={a['id']:a for a in reg['assets']}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;name='卧房 · 窗边棋局与盆景'
col=bpy.data.collections.new(name);sc.collection.children.link(col)
def mat(n,rgb,rough=.55,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*rgb,1)
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7
 coord=nt.nodes.new('ShaderNodeTexCoord');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1,9,14)
 nt.links.new(coord.outputs['Generated'],scale.inputs[0]);nt.links.new(scale.outputs[0],noise.inputs['Vector'])
 ramp=nt.nodes.new('ShaderNodeValToRGB')
 for i,f in enumerate([.48,1.22]):ramp.color_ramp.elements[i].color=(*(c*f for c in rgb),1)
 nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
 return m
wood=mat('深胡桃',(.16,.058,.021));cypress=mat('旧柏木',(.31,.14,.058));brass=mat('磨亮的铜',(.49,.235,.066),.36,.7)
ink=mat('乌石',(.014,.022,.023),.24);ivory=mat('白石',(.81,.76,.61),.25)
paper=mat('麻纸',(.67,.51,.30));tea=mat('青釉',(.12,.31,.25),.19);leaf=mat('墨兰',(.052,.17,.043));gold=mat('榧木',(.63,.33,.106))
def obj(n,p,d,m,kind=0,b=.003):
 if kind==1:bpy.ops.mesh.primitive_cylinder_add(vertices=36,radius=.5,depth=1,location=p)
 elif kind==2:bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.5,location=p)
 else:bpy.ops.mesh.primitive_cube_add(size=1,location=p)
 o=bpy.context.object;o.name=n;o.scale=d;o.data.materials.append(m)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if kind==2:
  for f in o.data.polygons:f.use_smooth=True
 elif b:
  a=o.modifiers.new('圆角','BEVEL');a.width=b;a.segments=3
 return o
# west end of the north window, above the plank floor
x=5.92
obj('抽屉柜',(x,5.53,4.08),(.94,.55,.8),wood,b=.012)
for X in [-.39,.39]:
 for Y in [-.2,.2]:obj('柜脚',(x+X,5.53+Y,3.68),(.1,.1,.16),wood)
obj('压边',(x,5.53,4.51),(1.01,.61,.06),cypress,b=.009)
for j in range(3):
 z=3.825+j*.25
 obj('屉面',(x,5.24,z),(.85,.048,.217),cypress,b=.007)
 for X in [-.23,.23]:
  obj('铜饰',(x+X,5.208,z),(.064,.012,.051),brass,2)
  obj('拉手',(x+X,5.19,z),(.034,.033,.033),brass,2)
obj('兰盆',(x,5.5,4.64),(.265,.265,.22),tea,2)
obj('盆口',(x,5.5,4.73),(.235,.235,.032),tea,1)
obj('苔土',(x,5.5,4.749),(.211,.211,.011),ink,1)
random.seed(54)
for i in range(19):
 a=i*2.4;r=random.uniform(.09,.3);h=random.uniform(.24,.52)
 data=bpy.data.curves.new('兰叶','CURVE');data.dimensions='3D';data.bevel_depth=.011;data.bevel_resolution=2
 line=data.splines.new('BEZIER');line.bezier_points.add(4)
 for j,pt in enumerate(line.bezier_points):
  t=j/4;pt.co=(x+r*t*math.cos(a),5.5+r*t*math.sin(a),4.75+h*(1.78*t-(1.13 if r>.18 else .8)*t*t));pt.radius=[.42,.9,1,.63,.025][j];pt.handle_left_type=pt.handle_right_type='AUTO'
 o=bpy.data.objects.new('墨兰',data);col.objects.link(o);data.materials.append(leaf)
# travel game board on the west half of the tea table
X,Y,Z=7.035,4,4.46
obj('小棋盘',(X,Y,Z+.022),(.4,.4,.044),gold,b=.005)
for j in range(-6,7):
 for i in [0,1]:
  obj('棋线',(X+i*j*.028,Y+(1-i)*j*.028,Z+.0441),(.336 if not i else .001,.336 if i else .001,.0002),ink,b=0)
for j,(a,b) in enumerate([(3,3),(-3,-3),(2,-3),(-3,3),(-4,2),(-2,2),(-3,1),(0,0),(2,1),(2,2),(3,1),(2,4),(3,4)]):
 obj('棋子',(X+a*.028,Y+b*.028,Z+.051),(.026,.026,.014),[ink,ivory][j%2],2)
for j in range(3):
 obj('旧账册',(7.98,4.16,Z+.017+.034*j),(.30,.205,.034),[tea,paper,wood][j],b=.002).rotation_euler.z=j*.088
# original ink bamboo scroll
obj('挂轴',(7.1,2.13,5.28),(.76,.025,1.52),paper)
for z in [4.51,6.05]:obj('卷杆',(7.1,2.145,z),(.036,.036,.86),wood,1).rotation_euler.y=math.pi/2
for j in range(5):
 obj('竹节',(7.23-.05*j,2.148,4.71+.273*j),(.019,.006,.266),ink,b=.001).rotation_euler.y=-.18
 for l in range(3):
  o=obj('竹叶',(7.23-.05*j+(-1)**l*(.07+.035*l),2.152,4.81+.273*j-.04*l),(.034,.005,.18),ink,2);o.rotation_euler.y=(-1)**l*(.7+.18*l)
module=lib/'yuhang'/'bed_detail688.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(module),compress=True)
for k in ['yuhang','yuhang_after']:
 orig=root/assets[reg['buildings'][k]['blender']['id']]['path']
 assert orig.name==k+'.blend'
 bpy.ops.wm.open_mainfile(filepath=str(orig))
 s=bpy.context.scene
 with bpy.data.libraries.load(str(module),link=True,relative=True) as (src,dst):dst.collections=[name]
 s.collection.children.link(dst.collections[0])
 bpy.ops.file.pack_libraries()
 f=lib/k/(k+'_688.blend')
 bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,relative_remap=True)
 bpy.ops.wm.open_mainfile(filepath=str(f))
 s=bpy.context.scene
 assert bpy.data.libraries[0].packed_file
 assert len(s.collection.children[name].objects)>80
 print('DONE',k,len(s.objects),len(s.collection.children[name].objects),flush=True)


