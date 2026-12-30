"""卧姿与床枕接戏。仅在临时进程内布置穿衣替身，实际读回枕头、床面、帐幔及视锥。"""
from pathlib import Path
import sys,math,numpy as np
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from body691 import *
from bpy_extras.object_utils import world_to_camera_view
def space(s):
 dg=bpy.context.evaluated_depsgraph_get()
 v=[];f=[];names=[];pillow=0;removed=[]
 for orig in list(s.objects):
  if orig.type not in ('MESH','CURVE','SURFACE') or orig.hide_render:continue
  o=orig.evaluated_get(dg);mt=o.matrix_world
  box=[mt@V(i)for i in o.bound_box]
  if any(max(q[j]for q in box)<a or min(q[j]for q in box)>b for j,(a,b)in enumerate([(4.51,6.985),(3.191,5.901),(.294,2.38)])):continue
  name=orig.name.split('.')[0]
  if name in ('锦被','衾边','衾脚','衾口杏色封边'):
   removed.append(orig);continue
  me=o.to_mesh()
  try:
   base=len(v);v.extend(mt@vert.co for vert in me.vertices)
   for tri in me.loop_triangles:
    f.append(tuple(i+base for i in tri.vertices));names.append(name)
    if name.startswith('长枕'):pillow+=1
  finally:o.to_mesh_clear()
 assert len(removed)==4 and pillow>0,([o.name for o in removed],pillow)
 for ob in removed:ob.hide_render=True
 return BVHTree.FromPolygons(v,f,all_triangles=True),names,removed
def staging(s,bx,by,offset,tree,names):
 def cast(x,d,top=1.071):
  p,n,i,dist=tree.ray_cast(V((x,by-d,top)),V((0,0,-1)),.612)
  if i is None:raise ValueError((x,d,'beyond bed'))
  return p.z,names[i]
 x=bx+offset
 support=cast(x,.124)
 bed=cast(x,.903)
 assert support[1]=='长枕浅驼布套' and bed[1]=='苇席',(support,bed)
 verts=[];faces=[];parts=[];colors=[]
 def surface(label,col,fn,d0,d1,steps=26,ring=48):
  ix=len(verts)
  def face(q):
   faces.append(q);parts.append(label);colors.append(col)
  for i in range(steps+1):
   d=d0+(d1-d0)*i/steps
   for j in range(ring):
    a=2*math.pi*j/ring;px,h=fn(d,a)
    verts.append(V((px,by-d,h)))
    if i:
     r=ix+ring*i+j;t=ix+ring*i+(j+1)%ring
     face((r-ring,r,t,t-ring))
  face(tuple(ix+j for j in range(ring)))
  face(tuple(len(verts)-j-1 for j in range(ring)))
 def term(d,a):
  # 无身份体块，标识枕骨与下颌。
  f=math.sqrt(max(.001,1-((d-.124)/.119)**2))
  jaw=max(0.,min(1.,(d-.143)/.094))
  return x+.081*(1-.176*jaw)*cos(a)*f,.099*sin(a)*f+.017*jaw
 # Match the upward-facing, chin-towards-chest pose in the approved insert.
 tilt=Matrix.Rotation(-.135,3,'Y')@Matrix.Rotation(.482,3,'X')
 def pivot(u,d,z):
  q=tilt@V((u-x,.124-d,z))
  return x+q.x,.124-q.y,q.z
 pads=[]
 for i in range(57):
  d=.005+.238*i/56
  for j in range(48):
   u,t=term(d,j*pi/24)
   px,pd,pt=pivot(u,d,t)
   h,tag=cast(px,pd)
   pads.append((h-pt,px,pd,tag))
 z0,uc,dc,id0=max(pads)
 assert id0=='长枕浅驼布套',id0
 z0+=.0018
 surface('头',1,lambda d,a:(term(d,a)[0],term(d,a)[1]+z0),.005,.243,56)
 def cap(label,c,px,d0,z,a,b,h):
  def g(d,ang):
   l=math.sqrt(max(.001,1-((d-d0)/b)**2))
   return (px+cos(ang)*a*l,z+sin(ang)*h*l)
  surface(label,c,g,d0-b,d0+b,18,22)
 cap('鼻梁',1,x,.156,z0+.092,.012,.027,.021)
 cap('下颌',1,x,.202,z0+.067,.041,.029,.022)
 cap('唇线',3,x,.183,z0+.093,.019,.003,.0036)
 for j in (-1,1):
  cap('眼位',3,x+j*.032,.135,z0+.092,.015,.0022,.0038)
  cap('眉弓',3,x+j*.032,.113,z0+.092,.019,.0037,.0037)
 for j in [-1,1]:cap('耳',1,x+j*.079,.146,z0+.003,.011,.028,.015)
 for i,q in enumerate(verts):
  u,d,t=pivot(q.x,by-q.y,q.z-z0);verts[i]=V((u,by-d,z0+t))
 nu,nd,nz=pivot(x,.156,.113)
 def limb(name,c,p1,p2,r1,r2):
  def fun(d,a):
   t=(d-p1[1])/(p2[1]-p1[1]);r=r1+t*(r2-r1)
   return p1[0]+t*(p2[0]-p1[0])+r*cos(a),p1[2]+t*(p2[2]-p1[2])+r*sin(a)
  surface(name,c,fun,p1[1],p2[1],15,26)
 # The neck slopes on the front of the bolster. Keep the throat tucked inside the collar.
 skull=len(verts)
 def throat(d,a):
  t=(d-.161)/.159
  low=max(.82-.076*t,cast(x,d)[0]+.0053 if d<.296 else .742)
  return x+(.059+.014*t)*cos(a),low+(.058+.01*t)*(1+sin(a))
 surface('颈',1,throat,.161,.32,44,40)
 limb('衣领',0,(x,.255,.858),(x,.355,.817),.066,.089)
 # 国式里衣与宽袖，全身按实际厘米折算，逐节计入接触包络。
 ds=[.297,.326,.369,.471,.609,.738,.84,.94]
 rs=[.102,.161,.186,.168,.143,.148,.173,.146]
 hs=[.072,.089,.107,.116,.104,.099,.115,.112]
 lows=[.782,.742,.679,.638,.644,.649,.634,.639]
 def upper(d,a):
  rad=float(np.interp(d,ds,hs))
  return (x+float(np.interp(d,ds,rs))*cos(a),float(np.interp(d,ds,lows))+rad*(1+sin(a)))
 surface('衣身',0,upper,ds[0],ds[-1],51,32)
 for j in [-1,1]:
  cap('肩袖',0,x+j*.171,.382,.769,.066,.078,.073)
  limb('袖',0,(x+.176*j,.374,.768),(x+.229*j,.686,.704),.069,.066)
  limb('小臂',0,(x+.229*j,.678,.705),(x+.177*j,.916,.75),.062,.049)
  cap('手',1,x+j*.178,.95,.754,.042,.107,.038)
  limb('裤腿',0,(x+j*.094,.847,.741),(x+j*.097,1.218,.774),.101,.066)
  cap('膝',0,x+j*.097,1.213,.775,.074,.078,.068)
  limb('小腿',0,(x+j*.097,1.24,.781),(x+j*.115,1.583,.686),.069,.048)
  cap('袜',2,x+j*.111,1.591,.728,.049,.062,.091)
 # A soft neckline can follow the bolster while the skull remains a rigid body.
 for i,q in enumerate(verts):
  d=by-q.y
  if .149<d<.302 and q.z<.91 and i>=skull:
   rim=max(cast(q.x+b,d+a)[0] for a in (-.003,0,.003) for b in (-.002,.002))
   q.z=max(q.z,rim+.004)
 mannequin=BVHTree.FromPolygons(verts,faces)
 clashes=sorted({parts[i]+' × '+names[j] for i,j in mannequin.overlap(tree)})
 occ=V((uc,by-dc,cast(uc,dc)[0]+.0018))
 feet=[V((x+j*.111,by-1.591,.637))for j in (-1,1)]
 heel=[round(mannequin.find_nearest(q)[3]+tree.find_nearest(q)[3],5) for q in feet]
 # Sample the actual source meshes and the projected area they contact.
 pads=[u for u in pads if (z0-u[0])<.005]
 near=mannequin.find_nearest(occ)[3]+tree.find_nearest(occ)[3]
 result=dict(offset=offset,span=1.648,surface=round(bed[0],6),support=support[1],center=round(z0,6),pillowTop=round(support[0],6),
  compressionSamples=len(pads),occiputGap=round(near,6),heelGap=heel,contacts=clashes,head=[x,by-.124,z0],nose=[nu,by-nd,z0+nz],pitch=round(math.degrees(.482),2),neckSamples=sum(1 for q in verts if .180 < by-q.y < .251 and q.z<.88 and tree.find_nearest(q)[3] < .009))
 return verts,faces,colors,mannequin,result
def duvet(s,bx,by,actor):
 # Replacement for the flat quilt in this *temporary* blocking preview. Raise
 # a soft envelope over the clothes and check for intersection before rendering.
 nx,ny=129,146
 data=[];z=[];grid=[]
 for i in range(ny):
  d=.302+1.53*i/(ny-1)
  for j in range(nx):
   u=j/(nx-1);x=bx+(u-.5)*1.332
   y=by-(d+.047*exp(-((u-.5)/.105)**2)-.012*exp(-((abs(u-.5)-.158)/.085)**2))
   pt,no,idx,di=actor.ray_cast(V((x,y,1.304)),V((0,0,-1)),.696)
   grid.append((x,y))
   # Keep the top edge resting on the two ends of the bolster.
   ez=.649
   if i < 11:
    r0=abs((by-y)-.121)
    if r0<.185 and abs(x-bx)<.59:ez=max(ez,.779+.16*math.sqrt(max(0,1-(r0/.185)**2)))
   z.append(ez if idx is None else max(ez,pt.z))
 z=np.array(z).reshape(ny,nx)
 smooth=z.copy()
 for i in range(30):
  rim=np.pad(smooth,1,'edge')
  smooth=np.maximum(smooth,np.maximum.reduce([rim[1:-1,2:],rim[1:-1,:-2],rim[2:,1:-1],rim[:-2,1:-1]])-.0065)
 for i in range(19):
  rim=np.pad(smooth,1,'edge')
  smooth=(rim[1:-1,2:]+rim[1:-1,:-2]+rim[2:,1:-1]+rim[:-2,1:-1]+4*smooth)/8
 smooth=np.maximum(smooth,z-.003)
 cloth=[];quad=[];cols=[]
 for i in range(ny):
  v=i/(ny-1)
  for j in range(nx):
   u=j/(nx-1);k=i*nx+j
   drape=.033+.007*sin(v*11+u*49+sin(v*32))+.0032*cos(74*u-32*v)+.011*cos(31*u)*sin(12*v)**2
   cloth.append(V((*grid[k],smooth[i,j]+drape)))
   if i and j:
    quad.append((k-nx-1,k-1,k,k-nx));cols.append(int(i<13))
 mat1=mat('替身 · 绛红被','752B28',.78,style='linen');mat2=mat('替身 · 杏茶被缘','B89877',.84,style='linen')
 o=put(s,'排演 · 临时覆被',cloth,quad,cols,[mat1,mat2])
 o.modifiers.new('临时覆被厚','SOLIDIFY').thickness=.012
 contacts=actor.overlap(BVHTree.FromPolygons(cloth,quad))
 return len(contacts),o

def main(m,k,mode):
 out=work/m;src=out/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
 layout=json.loads((out/'yuhang_layout.json').read_bytes())['sickbed']
 bed=layout['anchors']['帐床']
 o=s.objects[bed[0]]
 assert math.dist(tuple(o.location),bed[1:])<.001
 bed=[o.name,*o.location]
 bx,by=bed[1],bed[2]+.851
 tree,names,removed=space(s);measures=[]
 for dx in (-.047,-.025,.025,.047,0.):
  verts,faces,colors,body,proof=staging(s,bx,by,dx,tree,names)
  print('stage',proof,flush=True);measures.append(proof)
 m=[mat('里衣 · 苎麻','999C8D',.765),mat('木色','BE9B75',.786),mat('被内','472D29',.947),mat('标记 · 眉眼线','765747',.84)]
 mark=put(s,'排演 · 卧榻',verts,faces,colors,m)
 sheetcontacts,sheet=duvet(s,bx,by,body)
 bpy.context.view_layer.update()
 cameras={};visibility={};views=[('rest',(5.401,4.535,1.319),(6.114,5.246,.932),52.31),('couch',(3.711,3.742,1.36),(5.997,4.629,1.035),28.13),
   ('profile',(5.399,5.164,1.081),(6.028,5.225,.915),41),
   ('uncover',(6.049,4.625,2.015),(6.049,4.771,.756),15.35)]
 for key,eye,aim,lens in views:
  name='sickbed_'+key;c=bpy.data.objects.new('排演_'+key,bpy.data.cameras.new('试拍_'+key));s.collection.objects.link(c)
  c.data.lens=lens;c.location=eye;c.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
  s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
  bpy.context.view_layer.update();s.camera=c
  pos=V(proof['nose']);xy=world_to_camera_view(s,c,pos)
  line=pos-V(eye)
  hit,p,normal,index,ob,mt=s.ray_cast(bpy.context.evaluated_depsgraph_get(),V(eye),line.normalized(),distance=line.length+.12)
  cameras[name]=dict(camera=c.name)
  visibility[key]=dict(eye=eye,aim=aim,lens=lens,nose=list(xy),hit=ob.name if ob else '')
 receipt=dict(site=k,space='yuhang.sickbed',project=digest(src),layout=digest(out/(k+'_layout.json')),program=digest(Path(__file__)),
  steps=measures,temporaryDuvetContacts=sheetcontacts,cameras=visibility,limits='独立布景预演，覆被为替身姿态临时铺设。全长、视线、床枕和衣物取几何抽样。布料覆盖只比对被面，无床垫力学、气道或演员动作结论。')
 print('CLIP',sheetcontacts,visibility,flush=True)
 save(out/(k+'_rest_sickbed.json'),receipt)
 assert all(not r['contacts'] and max(r['heelGap'])<.016 and r['occiputGap']<.006 and r['compressionSamples'] for r in measures)
 assert not sheetcontacts and all(t['hit']==mark.name and all(.075<coord<.925 for coord in t['nose'][:2])for t in visibility.values())
 if mode.startswith('render'):
  show=list(cameras)[:-1]
  trial=mode=='rendertrial'; res,spp=(934,10) if trial else (1344,20)
  folder=out/('trial' if trial else 'inspection')/('house_'+k)
  render(s,cameras,folder,show,res,spp)
  sheet.hide_render=True
  render(s,cameras,folder,['sickbed_uncover'],res,spp)
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])

