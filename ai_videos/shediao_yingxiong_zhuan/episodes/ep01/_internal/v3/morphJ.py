"""按原始 CC0 拓扑调整唇缘、眼睑及口腔。只作用于彩色表演的副本，保留所有原骨架与动作键。"""
import numpy as np
def oval3(name,parent,centre,sizes,shade,n=24):
 verts=[];polys=[]
 for i in range(11):
  a=math.pi*i/10
  for j in range(n):
   t=math.tau*j/n
   verts.append((centre[0]+math.cos(t)*math.sin(a)*sizes[0],centre[1]+math.sin(t)*math.sin(a)*sizes[1],centre[2]+math.cos(a)*sizes[2]))
   if i:
    idx=n*i+j;nxt=n*i+(j+1)%n;polys.append((idx-n,idx,nxt,nxt-n))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],polys)
 m=bpy.data.materials.get(name)or bpy.data.materials.new(name);m.diffuse_color=shade;m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=shade;bs.inputs['Roughness'].default_value=.59
 me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(polys));return add(name,me,parent)
def mouth_j(o,w):
 k=int(o['portrait']);p=o.parent
 x,y,z=w.T
 M=o.data
 N=len(M.vertices)
 assert N==len(x)
 def coords(v):
  c=np.empty(N*3,dtype='f');v.foreach_get('co',c)
  return c.reshape(-1,3)
 old=coords(M.vertices);basic=coords(M.shape_keys.key_blocks[0].data)
 assert abs(old-basic).max()<.0001
 q=abs(x);cut=np.clip((-.08-y)*50,0,1)
 ez=(z-.310);lz=z-.2282
 # Remove a doubled seal at midline and excessive lowering at commissures.
 lipdef=np.where(z<.2282,.0049,-.00292)*np.exp(-((z-.227)/.013)**2-(x/.022)**2)*np.clip((-.073-y)*30,0,1)
 curve=(.0066 if k in(6,5)else .0072)*np.exp(-((z-.228)/.014)**2-((q-.016)/.009)**2)*cut
 liddef=np.sign(z-.309)*.00194*np.exp(-((q-.0358)/.016)**2-(ez/.012)**2)*np.clip((-.073-y)*40,0,1)
 new=old.copy()
 lipweight=np.exp(-(lz/.0092)**2-(x/.0168)**2)*cut
 seal=np.where(lz<0,.00164,-.00113)*lipweight
 new[:,2]+=curve-lipdef+seal
 new[:,2]+=(.0005 if k not in (6,8)else .0010)*np.exp(-((q-.024)/.008)**2-(lz/.017)**2)*cut
 new[:,0]+=x*.052*np.exp(-((lz)/.022)**2-(x/.029)**2)*cut
 new[:,1]+=.0028*np.exp(-(lz/.018)**2-(x/.016)**2)*np.clip((-.135-y)*65,0,1)
 # set the resting upper lid across the top of the iris. Preserve gaze rotation.
 outer=np.exp(-((q-.0354)/.0162)**2-(ez/.012)**2)*np.clip((-.084-y)*37,0,1)
 new[:,2]+=-1.11*liddef-.00063*outer
 new[:,1]+=-.00108*outer
 # less fixed frown
 new[:,2]+=.0015*np.exp(-((q-.016)/.017)**2-((z-.336)/.013)**2)*np.clip((-y-.09)*40,0,1)
 new[:,1]+=.00125*np.exp(-((q-.012)/.018)**2-((z-.337)/.016)**2)*np.clip((-y-.09)*40,0,1)
 for pose in M.shape_keys.key_blocks:
  d=coords(pose.data)-basic
  if pose.name=='闭眼':
   d[:,2]*=.84;d[:,1]*=.71
  if pose.name=='发声':
   jaw=np.exp(-(x/.038)**2)*np.clip((-y-.085)*32,0,1)*np.clip((z-.155)/.034,0,1)
   lower=jaw*np.clip((.2293-z)/.0025,0,1)
   d[:,2]=-.0112*lower+.0006*lipweight*(lz>0)
   d[:,1]=.00094*lower
   d[:,0]-=x*.022*jaw
  if pose.name=='嘴角':
   d[:,0]+=x*.077*np.exp(-((q-.022)/.012)**2-((z-.229)/.016)**2)*cut
  if pose.name=='蹙眉':d*=.78
  pose.data.foreach_set('co',(new+d).astype('f').ravel())
 M.vertices.foreach_set('co',new.astype('f').ravel());M.update()
 # mouth cavity and upper teeth move with skull.
 mid=new[(q<.001)&(abs(z-.2296)<.0005)&(y<-.14),2].mean()
 oval3('口腔暗部',p,(0,-.107,mid-.003),(.023,.0045,.011),(.017,.0033,.0031,1))
 oval3('上切齿',p,(0,-.1085,mid+.00087),(.017,.00485,.00251),(.45,.344,.282,1))
 for ob in p.children:
  if ob.name.startswith(('巩膜','目光')):
   ob.location.y+=.00116;ob.location.z-=.00035
   if ob.name.startswith('目光'):
    for child in ob.children:
     if child.name.startswith(('瞳仁','虹膜')):
      child.scale.x*=1.078;child.scale.z*=1.142
  if ob.name.startswith('顶发'):
   ob.scale.y*=1.026;ob.scale.z*=1.018
 o['妆造复调']='J1_分离唇缘/下颌/眼睑/目光'
def refine(s,pl):
 src=base/'source/GEO-head_animation_realistic.npy'
 assert hashlib.sha256(src.read_bytes()).hexdigest()=='983de6a8353c02362a074b3553bd1a1f56d2a08dd8b84b4adbc45efdabaae721'
 w=np.load(src,allow_pickle=False)
 for o in list(s.objects):
  if o.get('portrait',''):mouth_j(o,w)
 bpy.context.view_layer.update()