"""游戏图17的池岸与外驳岸。两者分开施工，禁止在原作画出的直角台地边缘添加山坡。"""
from foundation import *
from collections import deque
def outline():
 grid=cells(119);walked=visible_cells();land=set()
 for (u,v),t in grid.items():
  if (u,v)in walked:land.add((u,v));continue
  if t in (23,24)or(v<15 and u>=118)or(v>34 and 55<=u<=65):continue
  if t<12 and (u<34 or v<-23):continue
  land.add((u,v))
 sea=set();queue=deque([(-10,-64)])
 while queue:
  u,v=queue.popleft()
  if (u,v)in sea or (u,v)in land or not(-10<=u<=190 and -64<=v<=117):continue
  sea.add((u,v))
  for du,dv in ((0,1),(0,-1),(1,0),(-1,0)):queue.append((u+du,v+dv))
 lakes={(u,v)for u in range(-10,191)for v in range(-64,118)}-sea-land
 pools=[]
 while lakes:
  q=deque([lakes.pop()]);pool=set(q)
  while q:
   u,v=q.popleft()
   for du,dv in ((0,1),(0,-1),(1,0),(-1,0)):
    a=(u+du,v+dv)
    if a in lakes:pool.add(a);lakes.remove(a);q.append(a)
  pools.append(sorted(pool))
 return grid,land,walked,sea,sorted(pools,key=len,reverse=True)
def retaining(R):
 grid,land,walked,sea,pools=outline()
 random.seed(7224);s=R.scene
 discard=[o for o in s.objects if o.get('part')in ('forest.fringe','forest.gully')or o.get('part')=='outside.reeds'and o.name.startswith(('环池碎岩','叶片 · 环池碎岩'))]
 bpy.data.batch_remove(ids=discard)
 R.zone('forest','25 · 洞天石岸');R.group('revetment','驳岸 · 双向错缝石砌墙与收边砖',True)
 N=Grove(R);g=N.geo;p=lambda u,v,h=0:place(17,u,v,h)
 tones=[goldstone('岸砖'+str(i),a,.597)for i,a in enumerate(('666056','615D52','6B6454','544F46','58584F','7F7663','757165'))]
 for m in tones:attach(m,'mossy_rock',.537,.343,(.897,.852,.813),False,.52,.008,.705)
 spans=defaultdict(list);n=0
 for u,v in sorted(land):
  for du,dv in [(1,0),(0,1),(-1,0),(0,-1)]:
   if (u+du,v+dv)not in sea:continue
   if v<=16 and 117<u<128 or v>=33 and 56<=u<=65 and v<=48:continue
   if abs(du)>0:spans[(du,dv,u)].append(v)
   else:spans[(du,dv,v)].append(u)
 def ash(point,tangent,normal,L,W,H,A):
  # Long arris blocks with stepped cap and tiny individually cut corners.
  v,f=g.bins[A];off=len(v)
  for z,inset in [(-H*.5,.005),(-H*.5+.005,0),(H*.5-.006,0),(H*.5,.006)]:
   for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)):
    v.append(point+tangent*(sx*(L*.5-inset))+normal*(sy*(W*.5-inset))+Vec((0,0,z)))
  for k in range(3):
   for i in range(4):
    x=off+4*k+i;y=off+4*k+(i+1)%4;f.append((x,y,y+4,x+4))
  f.append(tuple(off+j for j in (12,13,14,15)));f.append(tuple(off+j for j in (3,2,1,0)))
 for (du,dv,a),coords in spans.items():
  normal=Vec((du,-dv,0));tangent=Vec((-dv,-du,0))
  line=[]
  for i in sorted(coords):
   if not line or i-line[-1][-1]>1:line.append([])
   line[-1].append(i)
  for runs in line:
   centre=(runs[0]+runs[-1])*.5
   P=(p(a,centre)if du else p(centre,a))+normal*(.318 if du else .337)
   length=len(runs)*(.65 if du else .61)
   for j in range(6):
    width=.223 if j==0 else .184
    count=max(1,round(length/(.541 if j==0 else .634)))
    pitch=length/count
    boundaries=[-.5*length]+[pitch*(k+j%2*.47+U(-.051,.051))-.5*length for k in range(1,count)]+[.5*length]
    z=-.06-.137*j
    for b,c in zip(boundaries,boundaries[1:]):
     x0=P+tangent*((b+c)/2)+normal*U(-.013,.003);x0.z=z
     # 8 mm above the measured bank plane. No retaining wall intrudes into the character grid.
     ash(x0,tangent,normal,c-b-.004,width,.132,random.choice(tones[4:]if j==0 else tones[:5]));n+=1
 g.flush('驳岸砌面')
 for o in R.cur.objects:o['support']='接岸压顶 · 高 6 mm'
 R.group('gully','九池天然岸石与浅水浮花',True)
 for m in N.grey:attach(m,'mossy_rock',.824,.862,(.922,.977,.904),False,.498,.027,.815)
 wet=set(q for pool in pools for q in pool)
 for u,v in sorted(land):
  tile=grid[u,v]
  if (u,v)in walked or not 53<=tile<=216:continue
  x,y,z=p(u,v)
  def close(cell):return min(((cell[0]-i)**2+(cell[1]-j)**2 for i in range(cell[0]-1,cell[0]+2)for j in range(cell[1]-1,cell[1]+2)if(i,j)in walked),default=4)
  d=U(.222,.382)if close((u,v))<=1 else U(.275,.463)
  g.rock(random.choice(N.grey),(x,y,-.095),(d*.759,d*.786,U(.219,.511)),14,9,.257)
  if random.random()<.38:N.grass(x,y,.008,23,.214,U(.133,.412))
  for du,dv in [(1,0),(0,1),(-1,0),(0,-1)]:
   if (u+du,v+dv)not in wet:continue
   for j in range(random.randint(1,3)):
    x1=x+.517*du+dv*U(-.24,.24);y1=y-.532*dv+du*U(-.236,.243)
    d=U(.174,.415)
    g.rock(random.choice(N.grey),(x1,y1,U(-.356,-.163)),(d,d*U(.78,1.15),d*U(.841,1.17)),13,8,.289)
 N.flush('池缘卵石')
 R.group('scree','浮萍与细碎落花')
 for i,pool in enumerate(pools):
  if len(pool)<6:continue
  for u,v in random.sample(pool,k=min(len(pool),int(2+len(pool)*.057))):
   x,y,z=p(u,v,-.367)
   for j in range(random.randint(4,11)):
    a=U(0,T);q=U(.01,.459)
    ctr=Vec((x+cos(a)*q,y+sin(a)*q,z+U(.0,.008)))
    direction=Vec((.026*cos(a),.026*sin(a),.004));perp=Vec((-direction.y,direction.x,.003))*.64
    g.face(random.choice(N.peach),ctr-direction,ctr-perp,ctr+direction,ctr+perp)
 g.flush('落英 · 池面')
 print('海池分界',n,[len(q) for q in pools],flush=True)
 return dict(basins=[dict(cells=len(c),uv=list(np.mean(np.array(c),axis=0)))for c in pools],tiles=len(land),blocks=n)
def fruit(R):
 N=Grove(R);random.seed(83911);R.zone('forest','25 · 洞天石岸');R.group('fruits','果桃与老枝 · 原作可取食果位')
 g=N.geo;grid=cells(119);walked=visible_cells()
 peach=[goldstone('桃实'+str(j),c,.629,scale=.14)for j,c in enumerate(['C36B49','CE7758','BE563E','E9B16C'])]
 for m in N.wood:attach(m,'bark_brown_02',.817,.886,(1.063,.873,.78),True,.64,.018,.42)
 anchors=[]
 for u,v in sorted(q for q in grid if grid[q]==230):
  # These events are blocked by the tree. Do not cover a fruitless, passable cell in other states.
  x,y,z=place(17,u,v)
  if (u,v)in walked:print('果位可穿行',u,v,flush=True);continue
  orig=Vec((x,y,-.048))
  top=orig+Vec((U(-.121,.124),U(-.127,.135),U(1.27,1.418)))
  mid=orig.lerp(top,.48)+Vec((U(-.088,.087),U(-.056,.064),0))
  w=random.choice(N.wood)
  g.rod(w,orig,mid,.114,.071,11);g.rod(w,mid,top,.075,.046,10)
  for j in range(5):
   angle=U(-.18,.18)+T*j/5
   stem=top.lerp(mid,U(-.18,.43));t=stem+Vec((.186*cos(angle),.186*sin(angle),.806+U(-.023,.166)))
   g.rod(w,stem,t,.043,.021,8)
   for m in range(4):
    q=angle+U(-1.34,1.34)
    tip=t+Vec((.456*cos(q),.456*sin(q),U(.211,.883)))
    g.rod(w,t,tip,.021,.006,7)
    for h in range(5):
     a=U(0,T);leaf=tip.lerp(t,U(.13,.627));sz=U(.08,.149)
     N.leaves.leaf(random.choice(N.tree),leaf,Vec((sz*cos(a),sz*sin(a),-.042)),.022,.018)
    if m or j>2:continue
    # A small hanging fruit at the accessible edge of the crown.
    pos=t+Vec((.061*cos(q),.061*sin(q),-.141))
    g.rod(w,t,pos,.006,.003,6);g.rock(random.choice(peach),pos,(.068,.065,.073),11,7,.061)
    anchors.append([u,v,*pos])
 N.flush('果桃')
 print('果枝',len(anchors),flush=True);return anchors
