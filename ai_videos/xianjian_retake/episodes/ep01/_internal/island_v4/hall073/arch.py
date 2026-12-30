from pathlib import Path
from mathutils import Vector as V
import bpy
w=Path(__file__).resolve().parent
root=w.parent/'inn070'
bpy.ops.wm.open_mainfile(filepath=str(w/'hall_review.blend'))
p=(root/'make_set.py').read_text('utf8')
exec(p[p.index("s=bpy.context.scene"):p.index('def coll(')])
exec(p[p.index("def uv("):p.index("def finish(")])
exec(p[p.index("def surface("):p.index("granite=")])
paper=surface('透光窗纸',(.7,.49,.29),glow=.48)
wall=surface('灰泥',(.42,.285,.16))
shade=surface('背墙',(.095,.061,.035))
for o in list(s.objects):
 if o.type!='MESH':continue
 if o.name.split(' ')[0] in ['C1','C2','C3','C4','C5']:o.hide_render=True;continue
 o.data=o.data.copy()
 o.data.materials.clear()
 mat=wood
 if o.name.startswith('Corridor'):mat=plank
 elif o.location.x>1.6 and max(o.dimensions)>2.5 and o.dimensions.y>2.4 and o.location.x<1.8:mat=paper
 elif o.location.y>7.5:mat=wall
 elif o.name=='Room':mat=shade
 o.data.materials.append(mat)
 size=o.dimensions
 def coords(x,y,z,n):
  a,b,c=[max(.0001,j*.5) for j in (o.bound_box[6][i]-o.bound_box[0][i] for i in range(3))]
  u=x/a*.5+.5;v=y/b*.5+.5;z=z/c*.5+.5
  r=u if abs(n.x)<.5 else v
  if o.name.startswith('Corridor'):return (.681+u*.091,.36+.59*v)
  if size.z<.26:return (.69+.074*(v if abs(n.z)>.5 else z),.346+.574*r)
  return (.684+.091*r,.348+.582*z)
 uv(o,coords)
for ob in list(s.objects):
 if ob.name.startswith(('baluster','distant')):ob.hide_render=True
 if ob.name=='Jamb':ob.data.materials[0]=shade
if True:
 old=__import__('json').loads((w.parents[2]/'previews/ep01_inn056_inputs/audio_preview.json').read_bytes())
 courtyard=bpy.data.images.load(str(Path(old['seedance']['groups'][0]['inputs'][6]['path']).resolve()))
 m=surface('天井',(.7,.7,.7),texture=courtyard,glow=1.5)
 me=bpy.data.meshes.new('Courtyard')
 me.from_pydata([(-2,-4,-1.6),(-2,10,-1.6),(-2,10,4.25),(-2,-4,4.25)],[],[(0,1,2,3)])
 ob=bpy.data.objects.new('Courtyard',me);s.collection.objects.link(ob);me.materials.append(m);uv(ob,lambda x,y,z,n:(.004+.219*((y+4)/14)**.48,(z+1.6)/5.85))
 ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False
 for y,dy in [(-2.22,2.48),(4.8,2.84)]:
  bpy.ops.mesh.primitive_cube_add(size=2,location=(1.579,y,.36))
  o=bpy.context.object;o.scale=(.014,dy,.36);o.data.materials.append(plank)
  uv(o,lambda x,y,z,n:(.684+.091*(y+1)/2,.344+.581*(z+1)/2))
def add(o):s.collection.objects.link(o);return o
exec(p[p.index('def light('):p.index("light('窗侧")])
light('窗光','SUN',(-6,0,4.5),(0,2,0),4.6,(1,.74,.48),.055)
light('檐下','AREA',(-2.45,-1,2.1),(.6,.8,.9),168,(1,.78,.58),3)
light('天井','AREA',(-2.6,4,2),(.6,5,1.2),125,(1,.81,.62),3)
light('房内','AREA',(2.41,.43,2.04),(2.17,1.9,1),14,(1,.73,.46),.8)
light('反光','AREA',(-.3,-2,2.3),(0,0,1),41,(.91,.92,1),2)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.47
s.render.resolution_percentage=100
s.frame_set(1)
s.camera=bpy.data.objects['HallAct01']
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(w/'hall_set.blend'))
for key in ['HallAct01','master']:
 s.camera=bpy.data.objects[key]
 s.render.filepath=str(w/(key+'.png'))
 bpy.ops.render.render(write_still=True)

