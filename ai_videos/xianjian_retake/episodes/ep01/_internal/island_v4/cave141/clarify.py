import bpy, math
from mathutils import Vector as V,Matrix as M
from pathlib import Path
w=Path(__file__).resolve().parent;s=bpy.context.scene;Z=V((0,0,1));D=V((1,1,0)).normalized();N=V((1,-1,0)).normalized()
st=V((.576,-23.904,0))+N*1.52
def cloth(name,rows,col):
 vs=[];faces=[]
 for j,(x,y,z,width,b) in enumerate(rows):
  for k in range(19):
   u=k/9-1
   vs.append(st+D*(x+b*.021*math.sin(u*9))+N*(y+u*width)+Z*(z+(1-b)*.021*math.sin(u*9)))
   if k*j>0:
    a=j*19+k;faces.append((a-20,a-19,a,a-1))
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],faces);m.materials.append(bpy.data.materials[col])
 o=bpy.data.objects.new(name,m);s.collection.objects.link(o)
 o.modifiers.new('衣料厚度','SOLIDIFY').thickness=.012
 return o
cloth('外衫 · 长袖',[(.0,.145,1.199,.11,0),(.28,.135,1.215,.132,0),(.56,.118,1.149,.15,.25),(.665,.10,1.05,.159,.92),(.723,.113,.83,.164,1),(.74,.147,.565,.181,1)],'4767a0')
cloth('袖边',[(.732,.136,.664,.181,1),(.746,.148,.571,.184,1)],'fff5da')
cloth('袖缘',[(.735,.143,.626,.183,1),(.753,.153,.534,.187,1)],'334c7e')
def cyl(a,b,r,c):
 bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=(b-a).length,location=(a+b)/2)
 o=bpy.context.object;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(bpy.data.materials[c])
for j in range(3):
 a=st-D*.22+N*(-.09*j-.036)+Z*1.216;cyl(a,a+.119*D,.014,'fff5da')
cyl(st-D*.3-N*.27+Z*1.214,st-D*.035+Z*1.214,.022,'fff5da')
cyl(st+D*.118-N*.27+Z*1.215,st-D*.27+N*.19+Z*1.22,.022,'fff5da')
p=V((-3.168,18.432,0));clump=next(o for o in s.objects if o.name.startswith('采集 止血草'))
for j in range(10):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1)
 o=bpy.context.object;o.parent=clump
 v=V((math.cos(j*2.4),math.sin(j*2.4),1.12+.65*math.sin(j*4)))
 o.location=v*1.04;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.scale=(.47,.22,1.72)
 o.data.materials.append(bpy.data.materials['94c94d'if j%2 else '77a135'])
for f in range(504,570):
 s.frame_set(f);o=s.camera
 o.location=p+N*2.71+D*1.72+Z*1.93
 o.rotation_quaternion=(p+D*.24+Z*.725-o.location).to_track_quat('-Z','Y')
 o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
s.render.filepath='//inserts/f';s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(w/'Peach141B.blend'),compress=True)
for f in (523,1549):
 s.frame_set(f);s.render.filepath=str(w/f'sample{f}.jpg');bpy.ops.render.render(write_still=True)

