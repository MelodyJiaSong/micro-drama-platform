import bpy as b,math,sys
from pathlib import Path
from mathutils import Vector
z=Path(__file__).resolve().parent
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=2;s.cycles.max_bounces=0;s.cycles.use_denoising=False
s.render.resolution_x=1672;s.render.resolution_y=941;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='Standard';s.view_settings.look='None'
s.timeline_markers.clear()
def material(col=None,tex=None,shape=False):
 m=b.data.materials.new("guide");m.use_nodes=True
 t=m.node_tree;t.nodes.clear();add=t.nodes.new;link=t.links.new
 out=add('ShaderNodeOutputMaterial');emit=add('ShaderNodeEmission');link(emit.outputs[0],out.inputs[0])
 if tex:
  node=add('ShaderNodeTexImage');node.image=b.data.images.load(str(tex));node.extension='EXTEND'
  link(node.outputs[0],emit.inputs[0])
 else:
  emit.inputs[0].default_value=(*col,1)
 if shape:
  normal=add('ShaderNodeNewGeometry');dot=add('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
  link(normal.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=(-.23,-.1,.45)
  bias=add('ShaderNodeMath');bias.operation='ADD';bias.inputs[1].default_value=.85
  link(dot.outputs['Value'],bias.inputs[0]);link(bias.outputs[0],emit.inputs[1])
 return m
cols=[(.01,.21,.94),(1,.176,.008),(.37,.034,.67)]
mats=[[material(tuple(min(1,v*t) for v in c),shape=True) for t in [1,.52,1.55]] for c in cols]
black=material((.006,.009,.02))
cast=['青年','少女','长辈'];people=[]
for o in list(s.objects):
 if o.type!='MESH':continue
 root=o
 while root.parent:root=root.parent
 if root.name not in cast:o.hide_render=True;continue
 k=cast.index(root.name);people.append((o,k))
 o.data.materials.clear();o.data.materials.append(black if o.name.startswith('眼') else mats[k][1 if o.name.startswith(('冠','发髻','靴','带')) else 2 if o.name.startswith(('手','面','鼻','领')) else 0])
for o in s.objects:
 if o.name.startswith('颈'):
  size=.72 if o.parent.parent.name=='少女' else .77
  o.scale=(size,size,size)
def mesh(coords,faces,mat):
 obj=b.data.meshes.new("stage");obj.from_pydata(coords,[],faces);obj.update()
 ob=b.data.objects.new("stage",obj);s.collection.objects.link(ob);obj.materials.append(mat)
 return ob
shots=[[0,1,2],[2],[0,1],[2],[1],[2],[0],[0,1,2]]
for n,frame in enumerate([47,62,99,153,199,262,334,425],1):
 if '--' in sys.argv and str(n) not in sys.argv[sys.argv.index('--')+1:]:continue
 s.frame_set(frame);cam=s.camera=b.data.objects['ST'+str(n)]
 for o,k in people:o.hide_render=k not in shots[n-1]
 b.context.view_layer.update()
 def local(x,y,dist):
  return cam.matrix_world@Vector(((x-836)*dist*36/1672/cam.data.lens,(470.5-y)*dist*36/1672/cam.data.lens,-dist))
 tex=z/'art'/('master.png' if n==1 else f'plate{n}.png')
 plane=mesh([local(x,y,40) for x,y in [(0,941),(1672,941),(1672,0),(0,0)]],[(0,1,2,3)],material(tex=tex))
 uv=plane.data.uv_layers.new()
 for j,xy in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[j].uv=xy
 objects=[plane]
 if n in (1,8):
  for k in range(3):
   loc=b.data.objects[cast[k]].matrix_world.translation
   b.ops.mesh.primitive_cylinder_add(vertices=[64,4,4][k],radius=[.39,.47,.43][k],depth=.018,location=(loc.x,loc.y,.012),rotation=(0,0,math.pi/4 if k==2 else 0))
   disk=b.context.object;disk.data.materials.append(mats[k][0]);objects.append(disk)
 # small registration marks on the visible set pieces, behind the performers
 pillars=[[(67,119),(342,119)],[(78,125),(129,119)],[(226,90)],[(92,110)],[(95,122),(313,96)],[(166,113),(379,117)],[(73,122),(320,122)],[(48,106),(96,41),(336,41),(393,107)]]
 tables=[(153,97),(21,127),(345,112),(15,119),(355,85),(67,100),None,(222,33)]
 burners=[None,None,(388,164),None,None,(15,172),None,(221,73)]
 def mark(p,count,r,c,dist,angle=0):
  if not p:return
  verts=[local((p[0]+r*math.cos(angle+i*math.tau/count))*1672/407,(p[1]+r*math.sin(angle+i*math.tau/count))*941/229,dist) for i in range(count)]
  objects.append(mesh(verts,[tuple(range(count))],material(c)))
 for p in pillars[n-1]:
  for i,(r,c) in enumerate([(8,(1,.88,.64)),(6.8,(.24,.072,.019)),(4.6,(1,.88,.64)),(3,(.24,.072,.019))]):mark(p,36,r,c,37-i)
 for p,count,c,angle in [(tables[n-1],4,(.63,.067,.033),math.pi/4),(burners[n-1],6,(1,.52,.028),0)]:
  mark(p,count,10,(1,.93,.71),37,angle);mark(p,count,7.7,c,36,angle)


 s.render.filepath=str(z/f'stage{n}.png');b.ops.render.render(write_still=True)
 for obj in objects:b.data.objects.remove(obj,do_unlink=True)


