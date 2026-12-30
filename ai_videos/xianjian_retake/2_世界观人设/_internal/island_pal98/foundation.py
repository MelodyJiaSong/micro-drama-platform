"""同一岛链的环境精修。依据密集采样保留净空；所有地形延伸均是导演可关闭的推断。"""
from peach import *
from surface_pass import attach
from mathutils import Matrix
def haze(m):
 # Beer-Lambert attenuation on remote surfaces only, to spare the lighting inside.
 # Absorption depends on range, not on a particular camera, or camera orientation.
 t=m.node_tree;n=t.nodes;l=t.links
 output=next(a for a in n if a.type=='OUTPUT_MATERIAL'and a.is_active_output)
 if not output.inputs[0].links:return
 sock=output.inputs[0].links[0].from_socket
 def at(ty,dx,dy):
  nd=n.new('ShaderNode'+ty);nd.location=output.location+Vec((dx,dy));return nd
 ray=at('LightPath',-120,-488)
 def mul(a,b,y,func='MULTIPLY'):
  node=at('Math',86+y*201,-468);node.operation=func
  l.new(a,node.inputs[0])
  if isinstance(b,float):node.inputs[1].default_value=b
  else:l.new(b,node.inputs[1])
  return node.outputs[0]
 trans=mul(mul(ray.outputs['Ray Length'],-.0077,0),0.,1,'EXPONENT')
 mist=at('Emission',311,-115);mist.inputs[0].default_value=(.39,.514,.573,1);mist.inputs[1].default_value=.481
 blend=at('MixShader',726,0);output.location.x+=948
 l.new(trans,blend.inputs[0]);l.new(mist.outputs[0],blend.inputs[1]);l.new(sock,blend.inputs[2]);l.new(blend.outputs[0],output.inputs[0])
 m['山岚']='按观察距离指数衰减，系数 0.0077/m，仅山体与远林。'
def mountains(R):
 random.seed(1671);r=np.random.default_rng(4433)
 s=R.scene
 R.zone('outside','20 · 松岚与山阴');R.group('back','远景推断 · 青山的阔叶群落')
 mats=[goldstone('松岚'+str(j),a,.92)for j,a in enumerate(('344839','2B473A','415641','426351','516743','46604B'))]
 for m in mats:
  attach(m,'aerial_grass_rock',.927,.704,(.656,1,.848),False,.56,.141,.133)
  haze(m)
 count=0
 for o in list(s.objects):
  if not o.name.startswith('远岫 · '):continue
  obj=o.data;verts=obj.vertices
  xyz=np.empty((len(verts),3),dtype='f');verts.foreach_get('co',xyz.ravel())
  sign=np.argmax(abs(xyz[0,:2]-xyz[1,:2]))
  width=int(np.flatnonzero(abs(np.diff(xyz[:,sign]))>3)[0])+1
  assert len(verts)%width==0,(o.name,width,len(verts))
  h=xyz[:,2].reshape(-1,width)
  orig=h.copy()
  for j in range(30):
   h[1:-1,1:-1]=.153*h[1:-1,1:-1]+.21175*(h[2:,1:-1]+h[:-2,1:-1]+h[1:-1,2:]+h[1:-1,:-2])
  h[:]=np.where(h>.6,.63*h+.081*orig+.159,h)
  verts.foreach_set('co',xyz.ravel());obj.update()
  haze(obj.materials[0])
  # Clumps of irregular sizes follow the actual elevation points. Leave exposed rock.
  slope=np.hypot(*np.gradient(h,.37,.37)).ravel()
  x,y,z=xyz.T
  p=.039*(1+np.cos(x*.13)*np.sin(y*.175)*.56)*np.where(slope>1.11,.271,1)
  locs=xyz[(z>.43)&(r.random(len(z))<p)]
  if len(locs)==0:continue
  canopy=Mesh(R)
  for v in locs:
   a,b,c=o.matrix_world@Vec(v)
   rr=U(.44,1.671)
   canopy.rock(random.choice(mats),(a,b,c+rr*.12),(rr,rr*U(.736,1.193),rr*U(.691,1.117)),7,4,.312)
  canopy.flush('山岚远林 · '+o.name.split()[-1],True)
  count+=len(locs)
 print('山岚远林',count,flush=True)
def blossom(R):
 random.seed(47382);N=Grove(R);g=N.geo
 R.zone('forest','21 · 桃林内外');R.group('bud','山桃细枝 · 花苞、嫩叶、花托与落英')
 # Thirteen overlapping gnarly sprigs instanced around the actual fork ends of the peach trees.
 s=R.scene
 swatches=[folio('桃花浅'+str(i),c,.36)for i,c in enumerate(['EFD3CA','F7D6D1','FFD2CA','FFA4AE','D57582','FFF0E0'])]
 branches=[];geos=[]
 for o in s.objects:
  if o.get('part')!='forest.garden' or o.name.split('.')[0]!='山桃':continue
  v=o.data.vertices
  if len(v)<14:continue
  # The 4-sided tips are the smallest unbranched part of the real tree mesh.
  for f in o.data.polygons:
   if len(f.vertices)!=4:continue
   p=v[f.vertices[0]].co;q=v[f.vertices[2]].co
   if p.z<2 or not .0055<(p-q).length<.00651:continue
   if U(0,1)<.26:branches.append(o.matrix_world@p)
 for q in range(16):
  before=set(R.cur.objects)
  base=Vec((0,0,0));v=U(.372,.614)
  for j in range(6):
   a=U(0,T);p=Vec((cos(a),sin(a),U(.14,1.07)))*U(.064,.395)
   g.rod(random.choice(N.wood),base,p,.0086,.0026,5)
   for i in range(10):
    u=U(.18,1.186);spin=i*2.4+q
    pt=p*u;d=Vec((cos(spin),sin(spin),U(-.76,1.054)))
    end=pt+d*U(.046,.127);g.rod(N.wood[1],pt,end,.0034,.0015,4)
    if i%2==0:g.leaf(random.choice(N.tree[1:]),pt,Vec((d.y,-d.x,U(-.153,.432)))*.172,.034,.012)
    for j2 in range(3):
     n=Vec((U(-1,1),U(-1,1),U(-.4,1))).normalized()
     basis=n.to_track_quat('Z','Y');r=U(.029,.061)
     c=end+n*U(.003,.034);m=random.choice(swatches)
     for j3 in range(5):
      a=j3*T/5;d=basis@Vec((cos(a)*r,sin(a)*r,.011));w=n.cross(d)*.482
      g.face(m,c,c+d*.61-w,c+d-w*.32,c+d+w*.32,c+d*.61+w)
  g.flush('花枝样架')
  obs=list(set(R.cur.objects)-before);parts=[]
  # Combine all petals and leaves of a twig into one mesh, allow linked editing.
  xyz=[];polys=[];indices=[];ms=[]
  for k,o in enumerate(obs):
   offset=len(xyz);xyz.extend([o.matrix_world@v.co for v in o.data.vertices])
   ms.append(o.data.materials[0])
   for f in o.data.polygons:
    polys.append(tuple(i+offset for i in f.vertices));indices.append(k)
  geo=bpy.data.meshes.new('花簇 '+str(q));geo.from_pydata(xyz,[],polys)
  for m in ms:geo.materials.append(m)
  geo.polygons.foreach_set('material_index',np.array(indices,dtype='i'));geo.update();geos.append(geo)
  bpy.data.batch_remove(ids=obs)
 for i,v in enumerate(branches):
  o=R.new('山桃盛放',random.choice(geos))
  o.location=v;o.rotation_euler=(U(-.64,.43),U(-.515,.52),U(0,T))
  scale=U(.768,1.264);o.scale=(scale,scale,scale)
 print('山桃枝梢',len(branches),flush=True)
def border(R):
 # Null tiles outside the map are filled along the coast only. Never invade the nine baths.
 random.seed(240965)
 N=Grove(R);g=N.geo;grid=cells(119);land=set();seen=visible_cells()
 R.zone('forest','21 · 桃林内外');R.group('fringe','地形推断 · 林地外岸的矮丘与水草')
 for (u,v),t in grid.items():
  if (u,v)in seen:land.add((u,v));continue
  if t in (23,24) or (v<15 and u>=118)or(v>34 and 55<=u<=65)or (t<12 and (u<34 or v<-23)):continue
  land.add((u,v))
 limit={};top={}
 for u,v in land:
  for j,i,a in [(u,v,limit),(v,u,top)]:
   p,q=a.get(j,(300,-300));a[j]=min(p,i),max(q,i)
 # Four cardinal edges of the outer island, only beyond depicted ground.
 bank=set()
 for (u,v)in land:
  for du,dv in [(0,-1),(0,1),(-1,0),(1,0)]:
   if any((u+i*du,v+i*dv)in land for i in range(1,160)):continue
   if u>114 and v<18 or 53<=u<=67 and v>=30:continue
   for l in range(1,11):
    x,y=u+du*l,v+dv*l
    if x>114 and y<17 or 53<=x<=67 and y>=32:continue
    if x<27 or x>147 or y<-30 or y>69:continue
    bank.add((x,y))
 def dist(u,v):
  j=limit.get(u,(100,-100));k=top.get(v,(100,-100))
  return min(min(abs(u-i)for i in k),min(abs(v-i)for i in j))
 def sample(u,v):
  x,y,z=place(17,u,v)
  z=noise.fractal(Vec((x*.127,y*.132,1.02)),.782,1.926,4)
  h=noise.fractal(Vec((x*.27,y*.29,4.13)),.689,1.843,4)
  t=min(1,dist(u,v)/10)
  return x,y,-.143+(.685+.581*z+.157*h)*sin(pi*t)**1.4-1.27*t**3
 for u,v in sorted(bank):
  if any((u+i,v+j)in seen for i in range(-2,3)for j in range(-2,3)):continue
  x,y,z=sample(u,v)
  if z<-.78:continue
  g.face(N.lawn[1],*[sample(u+i,v+j)for i,j in [(-.52,-.52),(-.52,.52),(.52,.52),(.52,-.52)]])
  if U(0,1)<.47:
   r=U(.361,.938)
   g.rock(random.choice(N.grey if z<-.119 else N.lawn),(x,y,z-r*.642),(r,r*.917,r*U(.672,1.203)),10,7,.273)
  if z<-.31:continue
  if (u*81+v)%19==3 and z>.01:
   N.woodlot(x,y,z-.172,U(3.117,6.334),False,True)
  elif z>-.056 and U(0,1)<.168:N.bush(x,y,z-.12,U(.486,1.17),U(.26,.66))
  elif z<-.03:N.grass(x,y,z-.04,13,.23,U(.207,.72))
 print('林地外岸',len(bank),flush=True)
 N.flush('林地外岸')
def verdure(R,meta):
 random.seed(46422);N=Grove(R);R.zone('tomb','22 · 灵月墓草甸')
 for i,(_,__,x,y)in enumerate(meta['mounds']):
  col=next(c for c in bpy.data.collections if c.name.startswith(('新冢 '+str(i))if i else '恩师灵月之墓'))
  R.cur=col;R.collision['tomb.tuft']=False;R.tag='tomb.tuft'
  for n in range(340 if not i else 49):
   r=math.sqrt(U(.003,.982));a=U(0,T)
   h=.512*math.sqrt(1-r*r)-.041
   N.grass(x+.531*r*cos(a),y+.693*r*sin(a),h,5,.018,U(.042,.163))
  N.flush('覆冢细草')
 R.group('memorial','墓前枯枝与青苗')
 for j in range(2804):
  x=U(-14.883,14.757);y=U(33.5,43.43)
  if 34.3<y<36.62 and -3<x<14 and random.random()<.932:continue
  if any(((x-q)/.67)**2+((y-r)/.892)**2<=1.021 for _,__,q,r in meta['mounds']):continue
  N.grass(x,y,-.026,14,.223,U(.064,.192))
  if j%90==0 and y>39:N.bush(x,y,-.074,U(.618,1.452),U(.496,1.015))
 N.flush('草甸')
