import bpy,hashlib,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
stage=root/'新稿'
model=stage/'bg89.blend'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=sha(model)
bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False)
s=bpy.context.scene
assert s.name=='华山论剑台' and s.camera.name.startswith('A')
night=bpy.data.scenes['华山论剑台 · 月隐']
extra=next(c for c in s.collection.children if c.name.startswith('08'))
assert s.view_layers[0].layer_collection.children[extra.name].exclude
cams={o.name[0]:o for o in s.objects if o.type=='CAMERA'}
prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.refresh_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'

from mathutils import Vector
from math import cos,sin,pi
marks=next(c for c in s.collection.children if c.name.startswith('07'))
def mesh(name,group,v,fa,materials,idx=None,smooth=True):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],fa);me.update()
 ob=bpy.data.objects.new(name,me);group.objects.link(ob)
 if len(materials):me.materials.append(materials[0])
 return ob
timber=bpy.data.materials.new('铜色标尺')
timber.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.68,.22,.058,1)
class Bag:
 def __init__(self):self.v=[];self.f=[];self.ids=[]
 def add(self,pts,faces,idx):
  base=len(self.v);self.v.extend(pts);self.f.extend([tuple(a+base for a in f)for f in faces]);self.ids.extend([idx]*len(faces))
 def flush(self,name,grp,mats,sm=True):
  return mesh(name,grp,self.v,self.f,mats,self.ids,sm)
 def stick(self,a,b,r,r2,idx=0,n=7):
  a=Vector(a);b=Vector(b);ax=(b-a).normalized()
  X=ax.orthogonal().normalized();Y=ax.cross(X)
  pts=[p+d*(X*cos(i*2*pi/n)+Y*sin(i*2*pi/n)) for p,d in [(a,r),(b,r2)]for i in range(n)]
  self.add(pts,[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]+[tuple(range(n,2*n))],idx)
def testfig():
 body=Bag()
 def pt(x,y,z):return (-5.95+x,1.54+y,.02+z)
 body.stick(pt(0,0,.79),pt(0,0,1.42),.146,.205)
 body.stick(pt(0,0,1.4),pt(0,0,1.58),.082,.08)
 body.stick(pt(0,0,1.53),pt(0,0,1.74),.096,.112,0,18);body.stick(pt(0,0,1.74),pt(0,0,1.8),.112,.048,0,18)
 for d1 in [-1,1]:
  body.stick(pt(0,d1*.087,.88),pt(-.12,d1*.16,.46),.103,.082)
  body.stick(pt(-.12,d1*.16,.46),pt(.07,d1*.22,.06),.079,.058)
  body.stick(pt(.1,d1*.22,.06),pt(-.15,d1*.22,.05),.065,.041)
  A=pt(0,d1*.16,1.38);B=pt(-.18,d1*.38,1.24 if d1<0 else 1.58)
  D=pt(-.54,d1*.46,1.51 if d1<0 else 1.79)
  body.stick(A,B,.075,.06);body.stick(B,D,.062,.044);body.stick(D,Vector(D)+Vector((-.11,0,.042)),.053,.044)
 return body.flush('测试标尺 · 仅供校验',marks,[timber])

fig=testfig()
s.render.resolution_percentage=50;s.cycles.samples=12
def save(k):
 s.camera=cams[k];s.render.filepath=str(root/(k+'标尺.jpg'));bpy.ops.render.render(write_still=True)
save('D')
fig.location=(5.95-1.58,.43-1.54,-.005)
other=fig.copy();marks.objects.link(other);other.data=fig.data.copy();other.location.x=5.95+1.58
other.data.materials[0]=timber.copy();other.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.064,.22,.44,1)
from mathutils import Matrix
pivot=Vector((-5.95,1.54,0))
fig.data.transform(Matrix.Translation(pivot)@Matrix.Rotation(pi,4,'Z')@Matrix.Translation(-pivot))
save('B');save('C')
assert sha(model)==source
