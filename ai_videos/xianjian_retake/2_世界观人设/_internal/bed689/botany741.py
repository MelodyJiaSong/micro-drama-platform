"""井脚、墙边与巷口的实物修复。叶片保留叶脊、伸展和下垂，近草沿铺面接缝生长。"""
import bpy,sys,numpy as np,math
from pathlib import Path
from mathutils import Vector as V
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from balance741 import stain,mathinput
I=np.int32;F=np.float32
def data(obj,attr='co'):
 m=obj.data
 v=np.empty(len(m.vertices)*3,F);m.vertices.foreach_get(attr,v)
 indices=np.empty(len(m.polygons),I);m.polygons.foreach_get('material_index',indices)
 return v.reshape(-1,3),indices
def batch(v,faces,idx):
 a=np.asarray(v,F);count=len(a);assert a.ndim==3
 f=np.array(faces,I).reshape(1,-1,3)+np.arange(count,dtype=I).reshape(-1,1,1)*a.shape[1]
 return a.reshape(-1,3),f.reshape(-1,3),np.repeat(np.array(idx,I),f.shape[1])
def replace(o,pieces,smooth=True):
 assert o.data.users==1 and not o.library and o.type=='MESH'and not o.data.library
 vs=[];fs=[];ids=[];off=0
 for v,f,c in pieces:
  if not len(v):continue
  assert len(f)==len(c) and f.min()>=0 and f.max()<len(v)
  vs.append(v);fs.append(f+off);ids.append(c);off+=len(v)
 v=np.vstack(vs);f=np.vstack(fs);ids=np.hstack(ids).astype(I)
 assert ids.max()<len(o.material_slots) and ids.min()>=0 and np.all(np.isfinite(v))
 m=o.data;old=len(m.vertices);m.clear_geometry()
 m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
 m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
 m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=I))
 m.polygons.foreach_set('material_index',ids);m.polygons.foreach_set('use_smooth',np.full(len(f),smooth,dtype=bool))
 m.update(calc_edges=True)
 assert len(m.polygons)==len(f)
 return dict(before=old,after=len(v),triangles=len(f),dims=[v.min(0).tolist(),v.max(0).tolist()])
def norm(a):return np.sqrt((a*a).sum(-1,keepdims=True)).clip(1.e-7)
def unit(a):return a/norm(a)
def blade(a,d,b,ids,rng,tiny=False):
 # 不对称的披针形叶，叶脉相对两翼隆起。沿叶长细分五段。
 n=len(a);U=lambda lo,hi:rng.uniform(lo,hi,(n,1))
 z=np.zeros_like(a);z[:,2]=1
 length=norm(d);side=unit(b)
 normal=unit(np.cross(d,b));normal=np.where(normal[:,2:3]<0,-normal,normal)
 width=length*U(.077,.152) if not tiny else length*U(.091,.184)
 sweep=side*length*U(-.121,.121)+z*length*U(.014,.193)
 twist=U(-.562,.562);asym=U(.78,1.152);fold=U(.091,.294)
 r=[a]
 faces=[]
 rows=[(.22,.64),(.475,1.),(.707,.788),(.881,.386)]if tiny else [(.263,.756),(.546,1.),(.801,.58)]
 for i,(t,w)in enumerate(rows):
  mid=a+d*t+4*t*(1-t)*sweep
  l=mid+(side+normal*twist*(t-.25))*width*w
  right=mid-(side+normal*twist*(t-.25))*width*w*asym
  rh=mid+normal*(width*w*fold)
  j=len(r);r.extend((l,rh,right))
  if i==0:faces.extend([(0,j+1,j),(0,j+2,j+1)])
  else:faces.extend([(j-3,j-2,j),(j,j-2,j+1),(j-2,j-1,j+1),(j-1,j+2,j+1)])
 j=len(r);r.append(a+d)
 faces.extend([(j-3,j-2,j),(j-2,j-1,j)])
 return batch(np.stack(r,axis=1),faces,ids)
def twig(a,b,r,ids,taper=.42):
 d=unit(b-a);right=unit(np.cross(d,np.broadcast_to([.73,-.329,.113],d.shape)))*r
 y=np.cross(d,right);v=[]
 for p,t in ((a,1),(b,taper)):
  v.extend([p+right*t,p+(-right*.5+y*.866)*t,p+(-right*.5-y*.866)*t])
 faces=[(j,(j+1)%3,j+3)for j in range(3)]+[(j+3,(j+1)%3,3+(j+1)%3) for j in range(3)]
 return batch(np.stack(v,1),faces,ids)
def grove(s):
 # 整树同移，保持树根、冠、树梢的父空间。西侧立面以外为封闭借景。
 g=next(c for c in bpy.data.collections if '15 借景 · 街巷和树影' in c.name and s.objects['巷尾乔木6'].name in c.objects)
 pieces=list(g.objects);a=pieces.index(s.objects['巷尾乔木6']);b=pieces.index(s.objects['巷尾乔木7'])
 group=pieces[a:b]
 assert len(group)==463 and group[-1].name=='冠叶.005'
 for ob in group:
  assert not ob.parent and not ob.library and ob.name in s.objects
  ob.location.x-=6.988
 bpy.context.view_layer.update()
 xmin,xmax=min((ob.matrix_world@V(p)).x for ob in group for p in ob.bound_box),max((ob.matrix_world@V(p)).x for ob in group for p in ob.bound_box)
 assert xmax<6.94
 assert all(max((ob.matrix_world@V(p)).x for p in ob.bound_box)<3.05 for ob in group if ob.name.startswith('根须'))
 return dict(pieces=[q.name for q in group],x=[xmin,xmax],trunk=list(group[0].location),shift=-6.988)
def shrub(o,rng,low=False):
 v,idx=data(o);assert len(v)%5==0 and len(idx)==4*len(v)//5
 assert o.matrix_world.is_identity
 arr=v.reshape(-1,5,3);ids=idx[::4]
 # 清空东西墙体、瓦檐、南巷步道。对每一整片作带余量的包围盒检查。
 mn=arr.min(1);mx=arr.max(1);x,y,z=mn.T;u,w,h=mx.T
 wall=(u>6.47)&(x<9.816)&(y<-30.53)&(w>-37.72)&(z<5.48)
 edge=(u>8.631)&(x<14.96)&(y<-30.44)&(w>-40.06)&(z<4.28)
 lane=(u>9.433)&(x<12.85)&(y<-25.112)&(w>-38.635)&(z<2.592)
 keep=~(wall|edge|lane)
 if low:keep&=~((y>-22.32)&(w<-19.32)&(x>5.96)&(u<9.197))
 # 近前景处，保留原有树丛的层次和外包络。远处低模不额外增加面数。
 near=((y>-30.69)&(u>5.7)&(x<16.55)&(z<7.3))|((y>-28.99)&(x<-4.8)&(z<2.624))
 if low:near=np.ones_like(keep,dtype=bool)
 far=keep & ~near; sel=keep & near
 q=arr[sel];m=ids[sel];n=len(q);a=q[:,0];d=q[:,4]-a
 b=q[:,1]-q[:,3];u=rng.uniform
 # 收窄大叶、轻度下垂，局部顶端卷曲。
 d*=u(.69,.963,(n,1));d[:,2]-=norm(d).ravel()*u(.093,.288,n)
 pieces=[batch(arr[far],[(0,2,1),(0,3,2),(2,4,1),(2,3,4)],ids[far]),blade(a,d,b,m,rng,tiny=low)]
 # 枝梗接在低矮新叶的根部，束生而非三角平片。
 active=(a[:,2]<2.32)&(a[:,1]>-28.99)&((a[:,0]>6.66)|(a[:,0]<-5.88))
 if low:active=(a[:,2]>.048)&(a[:,1]>-29.87)
 t=a[active]
 if len(t):
  base=t.copy()
  base[:,:2]=np.rint(t[:,:2]*5.5)/5.5
  base[:,2]=np.maximum(-.006,np.minimum(t[:,2]-.036,t[:,2]*.72-.031))
  parts=twig(base,t,u(.0011,.0029,(len(t),1)),np.full(len(t),7,I),.58)
  pieces.append(parts)
 if low:pieces.extend(well(o,rng))
 result=replace(o,pieces)
 result.update(culled=int((~keep).sum()),refined=int(sel.sum()),far=int(far.sum()))
 return result
def well(o,rng):
 # 以真实井心为依据。井壁压草、石脚匍匐，小叶保留叶梗，挑水一侧留出落脚面。
 U=rng.uniform
 angles=[]
 for angle,spread,n in [(.89,.29,12),(1.48,.31,7),(2.74,.38,9),(3.66,.29,11),(4.128,.14,6),(5.84,.211,7)]:
  angles.extend(U(angle-spread,angle+spread,n))
 a=np.repeat(angles,rng.integers(3,8,len(angles)))[:,None];n=len(a)
 radius=U(.8835,.9047,(n,1));z=np.zeros((n,3));z[:,2]=1
 vec=lambda t:np.concatenate([np.cos(t),np.sin(t),np.zeros_like(t)],axis=1)
 base=np.array([7.52,-20.731,-.005])+vec(a)*radius
 facing=vec(a+U(-1.17,1.17,(n,1)))
 tip=base+facing*U(.007,.063,(n,1))+z*U(.012,.035,(n,1))
 d=facing*U(.021,.065,(n,1))+z*U(-.002,.024,(n,1))
 idx=rng.choice([0,2,3,4,7],n)
 return [twig(base,tip,U(.0005,.00095,(n,1)),np.full(n,4,I)),blade(tip,d,np.cross(z,facing),idx,rng,True)]
def grass(o,rng):
 # 从旧草叶簇中抽取根位，归到最近的真实横缝或错缝，不从整板中冒出。
 assert o.matrix_world.is_identity
 v,idx=data(o);m=o.data;f=np.empty(len(m.loops),I);m.loops.foreach_get('vertex_index',f)
 tri=f.reshape(-1,3)
 first=tri[np.all(v[tri[:,:2],2]<-.014,axis=1)]
 roots=v[first[:,:2]].mean(1)
 x,y=roots[:,:2].T
 j=np.rint((-12.864-y)/.716).astype(int)
 xx=(x+13.51-.575*(j%2))/1.159
 dx=-13.51+.575*(j%2)+(np.floor(xx)+.5)*1.159-x
 dy=-12.864+(np.floor((y+12.864)/.716)+.5)*.716-y
 use=np.abs(dx)<np.abs(dy)
 valid=(np.minimum(np.abs(dx),np.abs(dy))<.081)&(j>=0)&(j<20)
 roots[:,0]+=dx*use;roots[:,1]+=dy*~use
 x,y=roots[:,:2].T
 valid&=~(((x>12.021)&(y>-17.36)&(y<-14.8))|((x>9.397)&(x<12.829)&(y<-24.34))|((x>2.098)&(x<4.739)&(y>-13.33)))
 valid&=(np.hypot(x-7.52,y+20.731)>1.26)
 roots=roots[valid];roots[:,2]=-.007
 assert len(roots)>184
 a=np.repeat(roots,rng.integers(3,8,len(roots)),axis=0)
 n=len(a);U=lambda lo,hi:rng.uniform(lo,hi,(n,1))
 a[:,:2]+=rng.uniform(-.003,.003,(n,2))
 theta=U(0,2*math.pi);zero=np.zeros_like(theta);z=np.array([0,0,1])
 base=np.hstack([np.cos(theta),np.sin(theta),zero]);side=np.cross(z,base)
 length=U(.046,.153)*np.where(a[:,1:] [:,:1]>-13.26,.51,1)
 tall=U(.569,.996);lean=U(.222,1.06);sway=U(-.66,.66);width=U(.00122,.00374)
 v=[];faces=[]
 for i,t in enumerate([0,.223,.498,.736,.884,1.]):
  c=a+length*((t**1.77)*lean*base+(t*t)*side*sway*.30+(t*(1.44-.58*t)-t**4*(lean**2)*.41)*tall*z)
  if i==5:
   v.append(c);faces.append((8,9,10))
  else:
   b=(side+z*t*sway)*width*(1-t**2.05)
   v.extend((c+b,c-b));j=i*2
   if i:faces.extend([(j-2,j-1,j),(j,j-1,j+1)])
 piece=batch(np.stack(v,1),faces,rng.choice([0,1,1,2,3,3,4],n))
 res=replace(o,[piece]);res.update(roots=len(roots),sprigs=n)
 return res
def straw(s,rng):
 # 老大束缩回散芦之下，留住屋脊到檐口的实体。额外散梗逐束跟随坡面收梢。
 units=[ob for ob in s.objects if ob.name.split('.')[0]=='草苫束']
 assert len(units)==256
 tip=[]
 for q in units:
  assert q.data.users==1 and q.type=='MESH' and not q.parent
  v,_=data(q);mat=np.asarray(q.matrix_world)
  end=mat[:3,3]+mat[:3,2]*v[:,2].max()
  tip.append(end)
  q.scale[0]*=.67;q.scale[1]*=.61;q.scale[2]*=.871
 tips=np.array(tip);n0=len(tips)
 # 用现有外层芦草作为同一物体，不改变层级与门的锚点。
 cover=s.objects['西舍 · 逐层苫芦']
 assert cover.data.users==1
 m=cover.data
 old,idx=data(cover);m.calc_loop_triangles()
 f=np.empty(len(m.loop_triangles)*3,I);m.loop_triangles.foreach_get('vertices',f)
 g=np.empty(len(m.loop_triangles),I);m.loop_triangles.foreach_get('polygon_index',g)
 o=np.repeat(tips,10,0);n=len(o)
 side=np.sign(o[:,:1]+9.481)
 U=lambda lo,hi:rng.uniform(lo,hi,(n,1))
 base=o+np.hstack([side*U(-.462,-.291),U(-.041,.041),U(.19,.291)])
 bend=o+np.hstack([side*U(-.013,.061),U(-.065,.065),U(-.069,.063)])
 end=bend+np.hstack([side*U(.016,.131),U(-.046,.046),U(-.14,-.061)])
 inv=np.linalg.inv(np.asarray(cover.matrix_world))
 loc=lambda xyz:xyz@inv[:3,:3].T+inv[:3,3]
 colors=rng.integers(0,len(m.materials),n);r=U(.0021,.0051)
 return replace(cover,[(old,f.reshape(-1,3),idx[g]),twig(loc(base),loc(bend),r,colors,.73),twig(loc(bend),loc(end),r*.73,colors,.126)])
def adjust(s):
 rng=np.random.default_rng(7413012)
 info={'tree':grove(s)}
 print('moved',info['tree']['x'],flush=True)
 for name in ('树后密篁','巷边草和井缝草','砖隙春草'):
  o=s.objects[name];info[name]=grass(o,rng) if name=='砖隙春草'else shrub(o,rng,name.startswith('巷边'))
  print(name,info[name],flush=True)
 info['西舍']=straw(s,rng)
 for mat in bpy.data.materials:
  if mat.library or not mat.node_tree or not any(n in mat.name for n in ('逍 · 绿荫','逍 · 草叶')):continue
  tree=mat.node_tree
  bs=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if not bs:continue
  stain(tree,bs,(.681,.946,.839),'叶脉和背阴青色')
  mathinput(tree,bs,'Roughness','MINIMUM',.516,'蜡质微光')
  mathinput(tree,bs,'Emission Strength','MULTIPLY',.31,'湿叶散射')
 bpy.context.view_layer.update()
 return info
