"""卧房及下层暗板的同版交接验证。对错误路径与离地段单列结果。"""
from source46 import *
def inspect(k='yuhang'):
 out={};project=sha(T/(k+'_689.blend'));layout=sha(T/(k+'_layout.json'));prototype=sha(B/'body691.py')
 def f(n):return T/(k+'_'+n+'.json')
 def source(n,p=None):
  d=J(f(n))
  assert d['project']==project and d.get('layout',layout)==layout
  if p:assert d['program']==sha(B/(p+'.py')),n
  if 'body'in d:assert d['body']==prototype
  return d
 door=source('leaves','door695')
 assert door['angles']==[-172,172]and not door['contacts']and len(door['sweep'])==173 and not any(any(r[1:])for r in door['sweep'])
 out['door']=dict(poses=len(door['sweep']),angles=door['angles'],clear=min(door['aisle'],key=lambda q:q[3]),half=min(door['swing'],key=lambda q:q[3]))
 d=source('details');assert not d['intersections']
 j=source('joinery_first','cabinet699')
 assert not any(any(v[1])for v in j['sweep'])
 out['details']=dict(aisle=d['freePassage'],chairGap=d['chairGap'],footGap=d['footGap'],window=max(t[0]for t in d['openings']),drawer=max(t[0]for t in j['sweep']),samples=len(j['sweep']))
 slot=source('slot');assert not any(q['contact']for q in slot['tests'])
 if k!='yuhang':
  save(k+'_aperture46.json',out);return
 p=source('aperture_first','fitThrough698');assert p['reference']==sha(f('slot'))
 assert p['plate']==p['plate'][::-1]and not any(q[1]for q in p['plate'])
 out['plate']=dict(samples=len(p['plate']),maximum=max(t[0]for t in p['plate']),min=min(t[0]for t in p['plate']),hinge=p['pivot'],free=p['rays'])
 route=[]
 for path in p['paths']:
  seq=path['placements'];hit=[n for n,r in enumerate(seq)if r[3]]
  assert len(hit)==path['hitPoses']
  route.append(dict(path=path['nodes'],poses=len(seq),contactCount=len(hit),first=seq[hit[0]] if hit else None,last=seq[hit[-1]]if hit else None,minUpper=min(v[4][0]for v in seq if v[4])))
 assert route[0]['contactCount']and not route[1]['contactCount'];out['routes']=route
 c=source('clearance');assert not c['contactErrors']and all(v[-1]for v in c['landing'])
 out['clearance']=dict(poses=c['poses'],samples=c['samples'],landed=len(c['landing']))
 r=source('ascent_first','ascend698');assert r['aperture']==sha(f('aperture_first'))
 assert math.dist(r['entry'][-1],p['paths'][1]['nodes'][0])<1e-5
 positions=[]
 for (x,z),pair in zip(r['steps'],r['support']):
  for foot in pair:assert sum(1 for t in foot['points']if t[-1]and t[0]>=0)==foot['core']==18
  positions.append(dict(x=round(x+r['origin'][0],4),y=round(r['y']+r['origin'][1],4),z=z,core=[t['core']for t in pair],full=[t['full']for t in pair],lost=[sorted({q[0]for q in v['points']if not q[-1]})for v in pair]))
 out['stack']=dict(origin=r['origin'],footprints=positions,runs=[dict(lead=q['leader'],n=len(q['poses']),hits=sum(bool(t[6])for t in q['poses']))for q in r['runs']],bridge=len(r['bridge']),overlap=sum(bool(q[2])for q in r['bridge']))
 w=source('westrow_v1','furnitureCheck699');assert w['actor']==prototype
 win=[zone for v,zones in w['motions']for zone in zones]
 out['joinery']=dict(leaves=len(w['leaves']),positions=len(w['motions']),degrees=max(t[0]for t in w['motions']),clashes=[t['clashes']for t in win if t['clashes']],hingePairs=sum(len(t['hinge'])for t in win),motionError=max(v[-1]for v in w['axes']),draws=[(len(t['slides']),sum(bool(v[1])for v in t['slides']))for t in w['drawers']],approach=len(w['approach']),hits=[t for t in w['approach']if t[2]or any(h is None for h in t[-1])],palmExtra=[min(v[1]for v in row)for row in w['palm']])
 if f('grip_v2').is_file():
  g=source('grip_v2','handhold698');assert g['ascent']==sha(f('ascent_first'))
  assert math.dist(g['start'],r['entry'][0])<.00001 and math.dist(g['end'],p['paths'][1]['nodes'][0])<.00001
  seq=g['measures']
  reach={name:[q for q in seq if name in q['shoulder']]for name in ('左','右')}
  out['hand']=dict(poses=len(seq),reportedReach=g['reach'],handCount={n:len(v)for n,v in reach.items()},maxError=max(v[-1]for v in g['axes']),plate=len(g['lid']),plateHits=sum(bool(q[1])for q in g['lid']),hits=[q['collisions']for q in seq if q['collisions']],gaps={n:[min(row['near'][n][0]for row in v if n in row['near']),max(row['near'][n][1]for row in v if n in row['near'])]for n,v in reach.items()},shortestReserve={n:min(z['shoulder'][n][1]for z in v)for n,v in reach.items()},failed=[q['index']for q in seq if any(len(t)!=5 for t in q['shoulder'].values())],segments=dict(collections.Counter(q['segment']for q in seq)))
 for tie in sorted(T.glob(k+'_tie_*.json')):
  e=source(tie.stem[len(k)+1:],'bridge698');assert all(v==sha(f(n))for n,v in e['sources'].items())
  traces=e['traces'];lower,upper=e['links']
  assert math.dist(lower[0],source('actor_store')['trace'][161][2:6])<1e-5
  assert math.dist(upper[-1],source('actor_bed')['trace'][313][2:6])<1e-5
  assert math.dist(upper[0][:3],[s+y for s,y in zip(r['origin'],p['paths'][1]['nodes'][-1])])<1e-5
  assert math.dist(lower[-1][:3],[r['steps'][0][0]+r['origin'][0],r['y']+r['origin'][1],r['steps'][0][1]+.003])<1e-5
  out[tie.stem]=dict(links=e['links'],traces={n:dict(samples=len(q['positions']),hits=len(q['collisions']),low=min(s[1]for a in q['positions']for s in a[2]),missedRays=sum(12-s[0]for a in q['positions']for s in a[2]),minHitRays=min(s[0]for a in q['positions']for s in a[2]))for n,q in traces.items()})
 save(k+'_aperture46.json',out)
 for key,x in out.items():print(key,str(x)[:550],flush=True)
if __name__=='__main__':
 inspect('yuhang_after')
 inspect()

