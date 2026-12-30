from compare50 import *
from collections import Counter
import re
L=Path.cwd();S=T/'v2/acceptance.json'
def audit(k):
 profile=J(T/(k+'_daylight.json'));pr=sha(T/(k+'_689.blend'));la=sha(T/(k+'_layout.json'));pack=profile['packs'];spec=J(S)['projects'][k]
 assert pr==spec['project']['sha256']==profile['project'] and la==spec['layout']['sha256']==profile['desk']
 assert all(sha(T/n)==h for n,h in profile['packs'].items())
 assert all(sha(B/n)==h for n,h in profile['programs'].items())
 assert sha(T/(k+'_finish.json'))==profile['finish']
 allfiles={};missing=[]
 def read(lab,required=True):
  f=T/(k+'_'+lab+'.json')
  if not f.is_file():
   if required:missing.append(lab)
   return
  a=J(f)
  if isinstance(a,dict):
   assert a.get('project',pr)==pr and a.get('layout',la)==la,lab
   if a.get('blender') and isinstance(a['blender'],str):assert a['blender']==pr
  allfiles[lab]=doc(f)
  return a
 rooms={}
 for n in ('hall','loft','west','middle','bed','kitchen','store','sickbed','inn','linklower','linkannex','lower','annex','branch'):
  label=('blocking_' if n=='sickbed'else 'actor_')+n
  entry=read(label)
  if not entry: continue
  assert len(entry['trace'])==entry['poses']
  assert entry['standing']==1.77 and entry['shoulder']==.55
  prior=J(M/(k+'_'+label+'.json'))
  paths={}
  if n=='sickbed':assert entry['program']==sha(B/'body691.py')
  else:
   assert entry['prototype']==sha(B/'body691.py') and entry['program']==sha(B/'actors692.py')
   assert len(entry['trace'])==len(entry['boots'])
   if n=='branch'and 'previous'in entry:
    assert entry['routes729']==sha(B/'branch741.py')
    backup=T/entry['previous']['file'];a=J(backup)
    assert sha(backup)==entry['previous']['sha256'] and a['project']==pr and a['layout']==la and a['routes729']==sha(B/'pathsAll729.py')
    paths['failedDirect']=dict(file=doc(backup),issues=len(a['intersections']),feet=len(a['ground']),mesh=Counter(u.split('×')[-1]for row in a['intersections']for u in row[-1]),first=a['intersections'][0],last=a['intersections'][-1],detour=entry['detour'])
   else:assert entry['routes729']==sha(B/'pathsAll729.py') and entry['baseRoutes']==sha(B/'paths729.py')
  for route in sorted({v[0]for v in entry['trace']}):
   indices=[i for i,v in enumerate(entry['trace'])if v[0]==route]
   rows=[entry['trace'][i]for i in indices]
   states=dict(first=rows[0],last=rows[-1],samples=len(rows),modes=Counter(str(q[1])for q in rows))
   if 'boots'in entry:
    soles=[entry['boots'][i]for i in indices]
    states.update(minSupport=min(min(s[:2])for s in soles),feetMaxDelta=max(abs(s[2]-s[3])for s in soles),level=[min(min(s[2:4])for s in soles),max(max(s[2:4])for s in soles)])
   paths[route]=states
  rooms[n]=dict(poses=entry['poses'],samples=entry['samples'],oldTrace=prior['trace']==entry['trace'],oldFeet=prior.get('boots')==entry.get('boots'),obstacles=len(entry['intersections']),unsupported=len(entry['ground']),paths=paths)
 eps=read('through')
 assert not eps['incomplete'] and not eps['contacts'] and all(not r['contacts'] and not r['gaps']and not r['blocked']for r in eps['measurements'].values())
 portals={r:dict(stations=t['stations'],distance=t['distance'],narrow=t['minFree'],ceiling=t['ceiling'])for r,t in eps['measurements'].items()}
 ca=read('camera_clearance')
 camera={}
 if ca:
  assert ca['program']==sha(B/'travel698.py') and ca['headRadius']==.16
  stale=[n for n,h in ca['sources'].items()if sha(T/n)!=h]
  checks=[(y['minFree'],z['name'],y['height'],y['clear'])for z in ca['paths']for y in z['heights']]
  camera=dict(lines=len(ca['paths']),heightSamples=len(checks),lowest=min(checks),invalid=[v for v in checks if not v[3]],stale=stale,detail={q['name']:[v['minFree']for v in q['heights']]for q in ca['paths']if q['origin']in ('inn','branch')or any(w in q['name']for w in ('门石','远院','樟','砖廊','东南','岔口','横街'))})
  print(k,'CAM',camera)
 st=read('state')
 f=read('fabric')
 print('portal',len(portals),'states',[(u['at'],u['lo'])for u in st.get('seats',[])])
 mechanism={}
 for label in ['leaves','details','westrow_v1','slot','aperture_first','joinery_first','sweep729','gallery','counter','desk729','tie_v1','grip_v2','ascent_first','clearance']:
  now=read(label,False)
  if now is None:continue
  prior=M/(k+'_'+label+'.json')
  changes=[]
  if prior.exists():
   was=J(prior)
   changes=[t for t in now.keys()|was.keys()if now.get(t)!=was.get(t)and t not in ('project','layout','sources','source','ascent','actor','reference','aperture')]
  mechanism[label]=dict(changes=changes)
  if label=='sweep729':
   assert not any(v['hits']for v in now['components'].values())
   mechanism[label].update(items=len(now['components']),poses=sum(v['samples']for v in now['components'].values()))
  if label=='gallery':
   assert all(sha(T/(k+'_'+(''if n=='through'else'actor_')+n+'.json'))==h for n,h in now['sources'].items())and not now['contacts']
   mechanism[label]['tests']={n:len(v)for n,v in now['tests'].items()}
  if label=='desk729':
   assert now['source']==sha(T/(k+'_actor_hall.json'))and all(not t['obstacle']for q in now['reach']for t in q['poses'])
   mechanism[label]['samples']=[(q['target'],q['nearest'],len(q['poses']))for q in now['reach']]
  if label=='counter':
   assert now['source']==sha(T/(k+'_actor_hall.json')) and all(not u['contacts']for u in now['reach'])
   mechanism[label]['minGap']=min(p['w']for p in now['probes'])
 out=dict(revision='m50',instance=k,project=pr,layout=la,program=sha(Path(__file__)),actors=rooms,totals=dict(poses=sum(r['poses']for r in rooms.values()),hits=sum(r['obstacles']for r in rooms.values()),floor=sum(r['unsupported']for r in rooms.values())),portals=portals,gates=eps['portals'],fabric=f,transport=camera,mechanism=mechanism,inputs=allfiles,pending=missing)
 print('verified',k,out['totals'],'mechanism',[(n,v['changes'])for n,v in mechanism.items()],'pending',missing)
 save(k+'_actors50.json',out)
if __name__=='__main__':
 for k in ['yuhang','yuhang_after']:audit(k)

