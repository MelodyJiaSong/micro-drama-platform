import bpy as b,random
from pathlib import Path
F=Path(__file__).parent/'oval6/open42';sc=b.context.scene
b.context.preferences.filepaths.save_version=0
random.seed(154)
objs=list(b.data.objects)
col=b.data.collections.new('03  •  BEYOND THE GLADE');sc.collection.children.link(col)
def plant(n,x,y,z,a=None):
 source=random.choice([o for o in objs if o.name.split('.')[0]==n])
 o=source.copy();col.objects.link(o);o.location=(x,y,z)
 if a:o.scale=a
 o.rotation_euler[2]=random.uniform(-.42,.42)
 return o
for s in [-1,1]:
 for j in range(7):
  x=s*random.uniform(14,17)
  plant('Ridge',x,j*3-3,.2,(4,4.2,6.3))
 for j in range(19):
  x=s*random.uniform(10.9,13.5)
  y=random.uniform(.8,9)
  plant('Hill',x,y,.24,(random.uniform(1.2,2.25),1.26,random.uniform(1.3,2.84)))
  plant('Spruce',x,y,3,(1.8,1.8,1.93))
 for j in range(24):
  x=s*random.uniform(8.6,11.8);y=random.uniform(1.5,3)
  plant('Talus',x,y,.09,(.96,.83,.92))
  plant('Shrub',x,y,.72)
 for j in range(11):
  x=s*random.uniform(9.8,13.4)
  y=random.uniform(1.3,8)
  o=plant('Banyan',0,0,0)
  from mathutils import Vector
  origin=sum([Vector(k)for k in o.bound_box],Vector())/8
  o.location=Vector((x,y,0))-o.rotation_euler.to_matrix()@Vector((origin.x,origin.y,0))
  plant('Canopy',x,y,4)
# Low shrubs are grounded against the bank in the wider framing.
for o in objs:
 if o.name.split('.')[0]=='Shrub'and o.location.z>.44:
  plant('Talus',o.location.x,o.location.y+.22,.11,(.52,.42,o.location.z*1.24))
sc.frame_set(1);b.ops.wm.save_as_mainfile(filepath=str(F/'StudyRim.blend'),compress=True)
