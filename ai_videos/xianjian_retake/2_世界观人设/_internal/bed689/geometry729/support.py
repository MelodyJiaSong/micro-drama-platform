"""同版几何证据范围与可行站位。每条独立验证证据，不代签动作和发布。"""
from inventory import *
from PIL import Image
def photos():
 out={}
 for t in J(W/'review_index.json'):
  rows=out[t['item']]=[]
  for rel in t['paths']:
   p=B/rel
   if not p.is_file():rows.append(dict(path=resolve(p),present=False));continue
   with Image.open(p) as i:
    shape=i.size;i.verify()
   rows.append(dict(path=resolve(p),sha=sha(p),size=shape))
 print('Photos',sum(1 for a in out.values()for q in a if q.get('sha')),len({q.get('sha')for v in out.values() for q in v}))
 renders={}
 for x in J(W/'proof_view_index.json'):
  p=Path(x['im']);meta=Path(x['meta']);data=J(meta)
  assert data['image']==sha(p)and data['project']==sha(M/'yuhang_689.blend')and data['program']==sha(B/'still729.py')
  renders[x['camera']]=dict(file=resolve(p),metadata=resolve(meta),sha=sha(p),camera=data['view'])
 write('views.json',dict(reviewSet=out,seenRenders=renders))
def supplemental(k):
 project=sha(M/(k+'_689.blend'));layout=sha(M/(k+'_layout.json'))
 out={}
 for suffix in ['gallery','joinery_first','leaves','aperture_first','ascent_first','grip_v2','counter','clearance','sections','fabric','measure','details','state','lightbox','envelopes']:
  f=M/(k+'_'+suffix+'.json')
  if not f.is_file():continue
  x=J(f)
  if type(x)!=dict:continue
  project_id=x.get('project',x.get('blender'))
  if project_id!=project:continue
  assert 'layout'not in x or x['layout']==layout
  rec=dict(file=resolve(f),sha=sha(f),layout=layout,project=project)
  if suffix=='gallery':
   assert all(v==sha(M/(k+'_'+(''if n=='through'else'actor_')+n+'.json'))for n,v in x['sources'].items())
   assert x['program']==sha(B/'gallery694.py')and x['prototype']==sha(B/'body691.py')
   rec.update(tests={n:len(q)for n,q in x['tests'].items()},contacts=x['contacts'],tray=x['tray'],firstLast=[x['footfalls'][i]for i in (0,125,126,251)],limit=x['limit'])
   print(k,suffix,rec['tests'],len(x['contacts']))
  elif suffix=='counter':
   rec.update(reach=x['reach'][-1],contacts=sum(t['contacts']for t in x['reach']),turns=x['turns'])
   print(k,suffix,rec['reach'],rec['contacts'])
  else:
   rec.update(keys=list(x),brief={n:str(v)[:180]for n,v in x.items()if n not in ('site','layout','project','program')})
   print(k,suffix,[(n,len(v)if type(v)in (dict,list)else str(v)[:22])for n,v in x.items()if n not in ('site','layout','project','program')][:12])
  out[suffix]=rec
 write(k+'_supplement.json',out)
def corridor():
 u=J(W/'m43_yuhang_mesh.json');v=J(W/'m43_yuhang_after_mesh.json')
 delta={name:[u.get(name),v.get(name)]for name in sorted(set(u)|set(v)) if u.get(name)!=v.get(name)}
 fallen={n:d[1][:2]for n,d in delta.items() if d[1]and d[1][0][2]<.4 and d[1][1][2]<.55}
 low=[min(d[0][i]for d in fallen.values())for i in range(3)]
 high=[max(d[1][i]for d in fallen.values())for i in range(3)]
 q=J(M/'yuhang_after_actor_hall.json');tr=q['trace']
 measures={}
 for lab in ('大堂入口至梯脚','柜面绕到柜台后'):
  best=min((math.hypot(max(low[0]-p[2],0,p[2]-high[0]),max(low[1]-p[3],0,p[3]-high[1])),j,p)for j,p in enumerate(tr)if p[0]==lab)
  measures[lab]=dict(minXYtoBox=best[0],index=best[1],stance=best[2],lessFootReserve=best[0]-.34)
 print('after delta',len(delta),'fall',len(fallen),low,high,measures)
 write('instance_difference.json',dict(origin=sha(M/'yuhang_689.blend'),after=sha(M/'yuhang_after_689.blend'),differences=delta,fallenParts=fallen,envelope=[low,high],approach=measures))
def limits():
 s=J(W/'m43_yuhang_mesh.json');d=J(W/'m43_yuhang_poses.json')
 probes=[('well',326,'青石街砖.115','inn'),('hall',149,'踏鼻','hall'),('lower',103,'木门槛.004','lower'),('bed',5,'卧 · 门下槛','bed')]
 meta={}
 for path,i,hit,actor in probes:
  trace=d['traces'][path][i];x,y,z,a=trace['base']
  m=J(M/('yuhang_actor_'+actor+'.json'))
  nextfew=sorted([(math.dist(t[2:4],(x,y)),j,t,m['boots'][j])for j,t in enumerate(m['trace'])])[:4]
  meta[path]=dict(contact=trace,obstacle=s[hit][:2],nearestPeerPose=nextfew,sameVersion=sha(M/('yuhang_actor_'+actor+'.json')),peerContacts=m['intersections'],missing=m['ground'])
 print('toe',[(k,v['nearestPeerPose'][0][1])for k,v in meta.items()])
 doorway={}
 for label,y,level in [('lower',-1.263043,0),('bed',-.794909,3.6)]:
  vy=meta[label]['obstacle'];rib=vy[0][1]
  doorway[label]=dict(rim=rib,soleEnd=y+.049+.134,upperToe=y+.058+.14,top=vy[1][2],minimumTheoreticalRiseAtTip=vy[1][2]-level-.033,rule='仅以靴帮前缘包围盒估算。实测等身步态另见相邻姿态，无连续运动结论。')
 grab={}
 for name,n,xyz in [('well','提梁手握',(7.93,-19.52,1.385)),('pole','卧 · 独杆',(7.57,4.916,2.7125)),('towel','卧 · 巾帕',(8.24,-.24,4.985))]:
  if n not in s:continue
  box=s[n][:2];contact=[min(hi,max(lo,p))for lo,hi,p in zip(*box,xyz)]
  target=[(lo+hi)/2 for lo,hi in zip(*box)]
  if name=='pole':target[2]=xyz[2]
  grab[name]=dict(chest=xyz,target=target,centerDistance=math.dist(xyz,target),aabb=box,nearest=contact,distance=math.dist(xyz,contact),method='取胸高参考点至可辨受力段中心距离，属于可达性几何估算。另核实体直线和阻挡，不作手掌接触或抓握结论。')
 print('targets',[(k,round(v['centerDistance'],3))for k,v in grab.items()])
 write('restrictions.json',dict(toe=meta,sill=doorway,reach=grab,project=sha(M/'yuhang_689.blend')))
if __name__=='__main__':
 photos();corridor();limits()
 for k in ('yuhang','yuhang_after'):supplemental(k)

