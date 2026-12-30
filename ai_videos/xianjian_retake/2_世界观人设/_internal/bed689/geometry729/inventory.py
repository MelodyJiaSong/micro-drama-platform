"""按来源实测指纹，剥离全局工程变化，独立计算局部继承的证据。"""
from pathlib import Path
import json,hashlib,collections,functools,sys,math,re
W=Path(__file__).resolve().parent;B=W.parent;D=B.parents[2];repo=D.parents[1]
M=B/'m43';OLD=B/'m38'
def J(p):return json.loads(p.read_bytes())
def write(n,d):(W/n).write_text(json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
@functools.cache
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def resolve(p):return p.relative_to(repo).as_posix()
def check(d):
 p=repo/d['path'];observed=sha(p)if p.is_file()else None
 return dict(path=d['path'],expected=d['sha256'],measured=observed,ok=observed==d['sha256'])
def hashpayload(d):return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def compare():
 a=J(OLD/'v2/acceptance.json');old=J(W/'m38_yuhang_mesh.json');new=J(W/'m43_yuhang_mesh.json')
 source=J(OLD/'yuhang_layout.json');dest=J(M/'yuhang_layout.json')
 rec={}
 def region(d,box):
  return {n:t for n,t in d.items() if all(a<=hi and b>=lo for a,b,(lo,hi)in zip(*t[:2],box))}
 def deltas(area):
  x=region(old,area);y=region(new,area)
  def diff(x,y):
   remaining=collections.Counter(v[4]for v in y.values());changed={}
   for n,v in x.items():
    if remaining[v[4]]>0:remaining[v[4]]-=1
    else:changed[n]=v[:2]
   return changed
  return dict(box=area,n38=len(x),n43=len(y),removed=diff(x,y),introduced=diff(y,x))
 for k,box in {'west':[(-9.98,-2.52),(-1.95,5.99),(3.59,6.97)],'bed':[(5.01,12.49),(-1.9,5.99),(3.59,6.97)],'sickbed':[(-1.98,7.06),(-1.7,5.99),(-.012,3.33)],'store':[(7.08,12.5),(-1.9,6),(-.1,3.4)]}.items():
  t=a['tables']['yuhang/'+k];inherited=t['inheritance'];a36=J(repo/inherited['sourcePoses']['path'])
  proof=t['dimensions'][1]['evidence'][0]['report'];review=a['reviews'][proof]
  refs=[review['receipt'],review['evidence'],t['actor'],t['cameras'],inherited['sourcePoses'],inherited['sourceLayout'],*t['photos'],*[x for x in t['dependency'].values()if type(x)==dict and 'path'in x]]
  files=list(map(check,refs))
  current=M/Path(t['actor']['path']).name
  a38=J(repo/t['actor']['path']);a43=J(current)
  before=J(repo/t['cameras']['path']);now=J(M/Path(t['cameras']['path']).name)
  track={e:dict(old=hashpayload(a38.get(e)),new=hashpayload(a43.get(e)),match36to38=a36.get(e)==a38.get(e),match38to43=a38.get(e)==a43.get(e))for e in ('poses','standing','shoulder','trace','boots','distances','intersections','ground','program','prototype') if e in a38 or e in a43}
  poses=a43['trace']
  if k=='sickbed':pts=[q[1:4]for q in poses]
  else:pts=[q[2:5]for q in poses]
  def by_actor(changes):
   return {n:b for n,b in changes.items() if any(all(a-.385<=u<=c+.385 for u,a,c in zip(p[:2],*b))and b[0][2]-.08<=p[2]+1.83 and b[1][2]+.08>=p[2] for p in pts)}
  dif=deltas(box)
  rec[k]=dict(locked=[d['id']for d in t['dimensions']if d['locked']and d['id']in (2,6)],oldReviewer=review['reviewer'],proof=proof,refs=files,allRefsOK=all(x['ok']for x in files),layout={s:source[k][s]==dest[k][s]for s in source[k]},cameraFileMatch=before==now,m43Actor=resolve(current),m43Sha=sha(current),track=track,mesh=dif,addedNearTrace=by_actor(dif['introduced']),removedNearTrace=by_actor(dif['removed']))
  d=rec[k]
  print(k,'hashes',d['allRefsOK'],d['layout'],d['cameraFileMatch'],[(e,x['match36to38'],x['match38to43'])for e,x in track.items()if not x['match36to38']or not x['match38to43']],len(d['addedNearTrace']),len(d['removedNearTrace']))
 write('local_locks.json',rec)
def game():
 m={}
 for f in sorted((W/'game').glob('walkable_*.json')):
  x=J(f);ck=D/x['checkpoint'];assert sha(ck)==x['sha']
  k=f.stem[9:];m[k]=dict(grid=resolve(f),ck=resolve(ck),sha=x['sha'],map=x['map'],seen=len(x['seen']),blocked=len(x['blocked']),exits=x['exits'])
 paths={}
 for f in sorted((W/'game').glob('*/walk.json')):
  x=J(f)
  assert all(sha(f.parent/pt['frame'])==pt['sha256']for pt in x)
  paths[f.parent.name]=dict(frames=len(x),state=[[q['map'],q['u'],q['v']]for q in x])
 cp=D/'0_research/game_capture/_internal/_internal/s020_s119/ch23'
 out=dict(game=sha(repo/'Pal98/_capture/pal_rec.exe'),grids=m,routes=paths,frames=sum(t['frames']for t in paths.values()),supplement={i:sha(cp/f'before{i}.rpg')for i in (406,408,409,412,419)},log=sha(cp/'events.tsv'))
 print('game',len(m),len(paths),out['frames']);write('game_proof.json',out)
def project(k):
 x=J(M/(k+'_daylight.json'));project=x['project'];layout=sha(M/(k+'_layout.json'))
 assert project==sha(M/(k+'_689.blend'))
 c=J(M/(k+'_camera_clearance.json'));tr=J(M/(k+'_through.json'));sw=J(M/(k+'_sweep729.json'))
 assert c['project']==tr['project']==sw['project']==project and tr['layout']==c['layout']==layout
 bad=[n for n,s in c['sources'].items()if not (M/n).is_file() or s!=sha(M/n)]
 routes=[(path['name'],u['height'],u['minFree'],u['clear']) for path in c['paths'] for u in path['heights']]
 actors={}
 for card in ('lower','annex','inn','west','middle','hall','loft','kitchen','store','bed','linklower','linkannex','sickbed','branch'):
  f=M/(k+('_blocking_'if card=='sickbed'else'_actor_')+card+'.json')
  if not f.exists():continue
  doc=J(f);boots=doc.get('boots',[]);trace=doc['trace'];steps=[]
  assert doc['project']==project and doc['layout']==layout and len(trace)==doc['poses']
  if boots:assert len(boots)==len(trace)
  for i,t in enumerate(trace):
   if i==0 or trace[i-1][0]!=t[0]:steps.append([i,t[0],t[1:]])
  high=max([(max(t[2:4]),i,t,trace[i])for i,t in enumerate(boots)],default=None)
  chosen={'annex':[2,48,50],'lower':[16,23,123,369],'hall':[12,250,497,533,536],'loft':[635,725,787],'west':[137]}.get(card,[])
  actors[card]=dict(path=resolve(f),sha=sha(f),program=doc['program'],stature=doc['standing'],shoulder=doc['shoulder'],poses=doc['poses'],intersections=doc['intersections'],missing=doc['ground'],distances=doc['distances'],segments=steps,minSamples=min([min(t[:2])for t in boots],default=None),high=high,watch={i:[boots[i],trace[i]]for i in chosen if i<len(boots)})
 out=dict(project=project,layout=layout,actors=actors,actorCount=sum(q['poses']for q in actors.values()),passages=tr['portals'],measurements=len(tr['measurements']),throughContacts=tr['contacts'],throughIncomplete=tr['incomplete'],camera=dict(sourceBad=bad,paths=len(c['paths']),rows=routes,lowest=min(routes,key=lambda r:r[2]),unclear=[x for x in routes if not x[3]]),motion=dict(components=len(sw['components']),samples=sum(t['samples']for t in sw['components'].values()),hits=[n for n,t in sw['components'].items()if t['hits']]))
 print(k,'poses',out['actorCount'],'cameras',len(routes),out['camera']['lowest'],bad,'motion',out['motion'])
 write(k+'_m43Proof.json',out)
def own(k):
 tag='m43_'+k
 host=sha(W/'read_geometry.py')
 base=J(W/(tag+'_base.json'));sig=base['project']
 assert sig==sha(M/(k+'_689.blend'))and base['source']==host
 def read(s):return J(W/(tag+'_'+s+'.json'))
 for s in ['cross','cameras','poses']:
  if not (W/(tag+'_'+s+'.json')).is_file():return
  r=read(s);assert r['project']==sig and r['host']==host
 x=read('cross');p=read('poses');c=read('cameras')
 notes={'project':sig,'anchors':{n:dict(count=len(t),maxError=max(i[2] for i in t.values()))for n,t in base['anchors'].items()},'cameras':{},'widths':{},'stairs':{},'static':{},'rig':{}}
 def agg(p):
  return dict(n=len(p),touched=sum(bool(q['contact'])for q in p),unfounded=sum(bool(q['missing'])for q in p),pair=collections.Counter(v[0]+' × '+v[1]for q in p for v in q['contact']).most_common(),station=[i for i,q in enumerate(p) if q['contact']or q['missing']][:16])
 for phase,subset in [('traces',p['traces']),('turns',p['turns']),('tray',p['tray']),('landing',x['landing'])]:
  vals=notes['static'][phase]={name:agg(rows) for name,rows in subset.items()}
  print(k,phase,sum(q['n']for q in vals.values()),[(name,q['touched'],q['unfounded'],q['pair'][:2])for name,q in vals.items()if q['touched']or q['unfounded']])
 notes['stairs']=dict(rises=[q['floor'][0]for q in x['stairs']],leastWidthAt79cm=min(q['left'][0]+q['right'][0]for q in x['stairs']),leastHeight=min(q['ceiling'][0]for q in x['stairs']),footProbes=sum(len(q['shoes']) for q in x['stairs']),noFloor=sum(s[0]is None for q in x['stairs']for s in q['shoes']),poses=agg([v for q in x['stairs']for v in q['poses']]))
 for n,r in x['entries'].items():
  notes['widths'][n]=dict(center=r['center'],width=r['width'][-1],projectedWidth=round(r['left'][2][0]+r['right'][3][0],6),height=r['head'][3],poses=agg(r['poses']))
 for room,frames in c['views'].items():
  z={label:q for label,q in frames.items()if q['type']=='PERSP'}
  notes['cameras'][room]=dict(count=len(frames),maxDelta=max(max(q[n]for n in ('eyeDelta','targetDelta','lensOrScaleDelta'))for q in frames.values()),leastAxis=min(q['axis'][0]for q in z.values()),leastBody=min(q['body'][0]for q in z.values()),nearHalf=sum(q['underHalf']for q in z.values()),planClip=frames['plan']['clip'])
 for n,r in c['rig'].items():
  notes['rig'][n]=dict(count=r['count'],leastSpace=min((q['headMargin']for q in r.get('shots',{}).values()if q),default=None),rays=sum(q['visible']for q in r.get('shots',{}).values()if q))
 write(k+'_audit.json',notes)
 print(k,'stairs',notes['stairs'],'min cam',min(r['leastBody']for r in notes['cameras'].values()))
if __name__=='__main__':
 compare();game()
 for k in ['yuhang','yuhang_after']:
  project(k)
  try:own(k)
  except Exception as e:print(type(e),str(e))

