from pathlib import Path
base=Path(__file__).resolve().parent
prev=(base.parent/'inn056/layout.py').read_text(encoding='utf8')
code=prev[:prev.index('\nhall()')]
code=code.replace("s.frame_end=6","s.frame_end=2")
code=code.replace("assert actors['in'].location.y+.135 < -.1 and actors['in'].location.y < bpy.data.objects['T1'].location.y-.075","""assert all(a.location.y<bpy.data.objects['T1'].location.y-.25 for a in actors.values())
   row['postEdges']=[xy((1.5+dx,0,1.54)) for dx in (-.225,.225)]
   row['sillEnds']=[xy((x,.57,.095)) for x in (-1.39,2.36)]""")
code=code.replace("  cx,cy,cz,tx,ty,tz,lens=camdata",'''    if k=="c6":
     # A single low, continuous seated volume with its base on the floor.
     ob=actors[k]
     for vtx in ob.data.vertices:
      z=vtx.co.z; depth=max(0,min(1,(.246-z)/.076))
      u=max(0,min(1,(-vtx.co.x*.86-vtx.co.y*.51+.055)/.22))
      vtx.co.x-=.76*depth*u
      vtx.co.y-=.45*depth*u
     ob.data.update()
     assert min(v.co.x for v in ob.data.vertices)<-.82
  cx,cy,cz,tx,ty,tz,lens=camdata''')
code=code.replace("exec(template[template.index('def unit(')", "template=template.replace('(.14,1),(.76,1)','(.14,1),(.17,1),(.196,1),(.226,1),(.238,1),(.30,1),(.76,1)')\nexec(template[template.index('def unit(')")
exec(code)
# Keep the actual pillar, plinth, hall floor and threshold coordinates from R04.
# Extend the right side of the opening to match the visible gap of the retained live plate.
porch()
for ob in fixed[0].objects:
 x,y,z=ob.location
 if ob.name=='T1':
  ob.location.x=.495;ob.scale.x=1.865;ob.scale.z=.069;ob.location.z=.069;ob.color=(.19,.19,.19,1)
 elif ob.name=='Step':
  ob.location.x=.495;ob.scale.x=2.275
 elif x>1.6 and y<=.6:
  ob.location.x+=.87
 elif 1.29<x<1.42 and y>.4:
  v=V((x-1.39,y-1.18,0))
  from mathutils import Matrix
  ob.location=V((2.19,1.18,z))+Matrix.Rotation(.19,3,'Z')@v
  ob.rotation_euler.rotate_axis('Z',.19) if ob.name!='Ring1' else None
for ob in list(fixed[1].objects):
 if abs(ob.location.y-4.32)<.01 and abs(ob.location.x-2.24)<.01:bpy.data.objects.remove(ob,do_unlink=True)
for key in ('P1','P2'):
 bpy.data.objects[key].color=(.089,.089,.089,1)
section('04 · 室内石板与柱础')
for i in range(11):
 block(0,.08-i*.58,.0002,10,.009,.0006,211)
 for j in range(-4,5):
  block(j*1.14+.57*(i%2),-.21-i*.58,.0002,.008,.58,.0006,211)
for x in [-1.5,1.5]:
 block(x,0,.001,.565,.565,.038,141)
 block(x,0,.203,.541,.541,.039,152)
 block(x,0,.041,.52,.52,.161,170)
# Empty view from the retained R04 camera for master alignment.
c=collection('00 · 实景比对')
cam=bpy.data.objects.new('CAM.anchor',bpy.data.cameras.new('Anchor'));c.objects.link(cam)
cam.location=(2.25,-3.91,1.12);cam.rotation_euler=(V((.74,-.18,.64))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=45;cam.data.sensor_width=36
s.camera=cam;s.render.filepath=str(out/'check.png');bpy.ops.render.render(write_still=True)
pair={'c6':[.895,0,1.04,green],'c1':[-.36,-.80,1.74,blue]}
record('porch',[
 ('s3_st5',(2.40,-4.87,1.55,.35,-.24,.88,39),pair,''),
 ('s3_st8',(1.32,-5.02,1.20,.45,-.26,.89,43),pair,'')],1)

