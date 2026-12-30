"""连续墙体中的真实通高采光带。每樘洞口两端均可量测，不使用假窗或发光贴片。"""
from intervention import *
def shop(R):
 s=R.scene
 before=[o for o in list(s.objects)if o.get('part')=='palace.clerestory']
 bpy.data.batch_remove(ids=before)
 # Thin oiled gauze fixed to the outside of each stone frame. Its transmission comes from actual daylight.
 cloth=bpy.data.materials.new('石棂外纱 · 宣麻');cloth.use_nodes=True
 n=cloth.node_tree.nodes;l=cloth.node_tree.links
 n.clear()
 out=n.new('ShaderNodeOutputMaterial');out.location=(623,310)
 t=n.new('ShaderNodeBsdfTranslucent');t.location=(76,169);t.inputs[0].default_value=(.87,.797,.675,1)
 tr=n.new('ShaderNodeBsdfTransparent');tr.location=(80,452);tr.inputs[0].default_value=(.953,.972,1,1)
 mix=n.new('ShaderNodeMixShader');mix.location=(364,249);mix.inputs[0].default_value=.659
 l.new(t.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
 pale=goldstone('窗槛风化石','737571',.74,scale=.61);trim=goldstone('棂柱辉绿岩','465352',.671,scale=.78)
 attach(pale,'mossy_rock',.472,.388,(.77,.869,.943),False,.536,.0028,.81)
 attach(trim,'mossy_rock',.365,.262,(.715,.848,.937),False,.428,.0021,.71)
 meter=[];R.zone('day','29 · 实体高窗与进深')
 def select(room):
  R.group(room,'借光 · '+room,True)
  R.tag=room+'.windows';R.collision[R.tag]=True
 def frame(room,wall,nw,along,axis,depth,z0,z1,c,positive):
  sign=1 if positive else -1
  # The test chord passes through a clear gap between two mullions.
  def pos(u,off,v):return (u,axis+off,v)if along==0 else(axis+off,u,v)
  def slab(label,u,off,v,length,thick,h,m,bevel=.003):
   return R.block(label,*pos(u,off,v),*([length,thick]if along==0 else [thick,length]),h,m,bevel)
  z=(z0+z1)/2;h=z1-z0
  for t in (-1,1):slab('百叶压石',c,0,z+t*(h/2-.022),nw+.038,depth+.104,.045,pale)
  # The masonry projects past the frame on both sides.
  for t in (-1,1):slab('石窗样边',c+t*(nw/2-.023),0,z,.057,depth+.066,h,pale)
  panel=slab('油纱',c,sign*(depth*.41),z,nw-.072,.003,h-.063,cloth,0)
  panel['可透光']=True
  ribs=6 if nw>1.07 else 4
  pitch=(nw-.093)/ribs
  for i in range(1,ribs):
   u=c-nw/2+.0465+pitch*i
   slab('石棂方格',u,0,z,.024,.079,h-.08,trim,.002)
  for f in (-.199,.199):slab('棂芯短横',c,0,z+h*f,nw-.082,.042,.018,trim,.0017)
  sensor=c-nw/2+.0465+pitch*(ribs//2+.5)
  meter.append(dict(wall=wall,room=room,start=pos(sensor,-sign*(depth/2+.391),z),end=pos(sensor,sign*(depth/2+.412),z),gap=nw,height=h,thickness=depth,paper=panel.name,panelCenter=pos(c,0,z)))
 def patch(o,room,along,positive,z0,z1,start=None,end=None):
  points=list(zip(*[o.matrix_world@Vec(p)for p in o.bound_box]))
  ends=[(min(p),max(p))for p in points]
  x=(ends[1-along][0]+ends[1-along][1])*.5;t=ends[1-along][1]-ends[1-along][0]
  lo,hi=ends[along];height=ends[2][1];bottom=ends[2][0]
  if hi-lo<1.181 or height<z1+.158 or bottom>z0-.225:return
  assert abs(o.rotation_euler.z)<1e-3 or abs(o.rotation_euler.z-pi)<1e-3
  raw=o.name
  if room=='palace'and along==1 and not positive:
   # Either side of the raised shrine. The niche itself remains solid at this elevation.
   if hi<13:hi2=hi-.12
   else:hi2=hi
  else:hi2=hi
  rawmaterial=o.material_slots[0].material
  def band(label,a,b,u,v):
   if b-a<.006:return
   cx=(a+b)/2;cy=x;dx=b-a;dy=t
   if along:cx,cy,dx,dy=cy,cx,dy,dx
   return R.block(label,cx,cy,(u+v)*.5,dx,dy,v-u,rawmaterial,.006)
  # Maintain original identity, supports, aperture centre and door jamb dimensions.
  old=bpy.data.objects.get(raw);r=old.data.copy()
  mat=old.matrix_world.copy()
  def flatten(v):
   p=mat@v
   p.z=bottom+(p.z-bottom)*(z0-bottom)/(height-bottom)
   return mat.inverted()@p
  for item in r.vertices:item.co=flatten(item.co)
  old.data=r;r.update()
  band('窗上承重石枋',lo,hi,z1,height)
  width=hi2-lo;num=max(1,round(width/1.76))
  gap=width/num
  for j in range(num):
   start=lo+gap*j;end=lo+(j+1)*gap
   left=start+.249;right=end-.249
   if right-left<.33:band('窗间密梁',start,end,z0,z1);continue
   band('窗间短柱',start,left,z0,z1);band('窗间短柱',right,end,z0,z1)
   frame(room,raw,right-left,along,x,t,z0,z1,(left+right)*.5,positive)
  if hi2<hi-.01:band('窗侧补石',hi2,hi,z0,z1)
 select('palace')
 for o in list(s.objects):
  part=o.get('part','');name=o.name.split('.')[0]
  if part=='palace.walls':
   if name.startswith(('东面底墙','西侧南壁','西侧北壁')):patch(o,'palace',1,name.startswith('东'),6.206,6.879)
   elif name.startswith(('南墙','北墙')):patch(o,'palace',0,name.startswith('北'),6.206,6.879)
  elif part=='palace.doors'and name.endswith('石过梁'):patch(o,'palace',0,center(o).y>15,6.206,6.879)
 # Raised rear of the sculptural niche, between the crown and the roof.
 for sign in (-1,1):R.block('龛上收边',-10.357,15.4+sign*3.24,6.96,2.29,.24,.881,'wall',.005)
 R.block('龛顶压梁',-11.501,15.4,6.628,.24,6.62,.29,'wall',.005)
 R.block('龛高窗檐',-11.501,15.4,7.323,.24,6.62,.18,'wall',.005)
 for j in range(5):R.block('龛背短柱',-11.501,12.16+1.62*j,6.997,.24,.338,.49,'wall',.006)
 for j in range(4):frame('palace','后龛',1.286,1,-11.501,.24,6.773,7.233,12.97+1.62*j,False)
 for key,names,z0,z1 in [('hallway',('后廊侧墙',),2.815,3.24),('pill',('丹房西墙',),3.039,3.669),('clearwell',('池东石壁',),3.039,3.669),('vow',('花案侧墙',),3.139,3.688)]:
  select(key)
  for o in list(s.objects):
   if o.get('part')==key+'.walls'and o.name.split('.')[0]in names:patch(o,key,0 if key=='vow'else 1,False if key=='vow'else center(o).x>0,z0,z1)
 # Existing lintel trim stays out of openings; the next process checks the compiled apertures from both sides.
 bpy.context.view_layer.update()
 for key,code in [('palace','01'),('hallway','02'),('pill','04'),('clearwell','05'),('vow','06')]:
  target=next(c for c in bpy.data.collections if c.name.startswith(code+' · '))
  add=R.groups['day.'+key];target.children.link(add);R.areas['day'].children.unlink(add)
 s['高窗']='游戏视角不展示完整墙高。窗槛、油纱、窗棂为采光与已有影片连续性推断。详见实测窗洞。'
 print('完成实体门窗施工，借光窗',len(meter),flush=True)
 return meter
