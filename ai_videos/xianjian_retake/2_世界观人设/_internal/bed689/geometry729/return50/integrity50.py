from compare50 import *
from collections import Counter
def profile():
 states=['yuhang','yuhang_after']
 meshes=[J(W/('m50_'+k+'_mesh.json'))for k in states]
 bag=[Counter(v[4] for v in m.values())for m in meshes]
 diffs=[]
 for i,m in enumerate(meshes):
  lost=bag[i]-bag[1-i];items={}
  for n,v in m.items():
   if lost[v[4]]>0:items[n]=v;lost[v[4]]-=1
  assert not +lost
  diffs.append(items)
 print('State geometry',[(len(q),list(q))for q in diffs])
 save('stateDelta50.json',dict(instance=states,references=[doc(W/('m50_'+k+'_mesh.json'))for k in states],beforeOnly=diffs[0],afterOnly=diffs[1]))
 out={}
 for k in states:
  j=J(W/(k+'_actors50.json')); c=J(W/(k+'_optics50.json')); m=J(W/(k+'_summary50.json'));b=J(W/('m50_'+k+'_base.json'))
  print(k,j['totals'],j['pending'],j['transport']['lines'],j['transport']['lowest'])
  assert j['project']==b['project']==sha(T/(k+'_689.blend'))
  assert j['layout']==b['layout']==sha(T/(k+'_layout.json'))
  assert not j['pending'] and j['totals']==dict(poses=12685,hits=0,floor=0) and len(j['actors'])==14
  assert not j['transport']['stale'] and not j['transport']['invalid'] and j['transport']['heightSamples']==213
  assert len(j['portals'])==21 and len(c['rig'])==28 and not c['invalid']
  assert m['stairs']['count']==20 and not m['stairs']['footMiss'] and not m['stairs']['stand']
  assert all(x['p']==[[[],0],[[],0]]for x in m.values()if isinstance(x,dict)and 'p'in x)
  portals={}
  for n,a in c['cameras'].items():
   if a['type']=='PERSP':
    assert a['body'][0]>.16 and a['frameNearest'][0]>.5 and a['eyeDelta']<.001 and a['targetDelta']<.001
    portals.setdefault(n.split('/')[0],[]).append((n,*a['body'],*a['frameNearest']))
  assert all(len(r)==4 for r in portals.values())
  o=dict(project=j['project'],layout=j['layout'],cameras=portals)
  mf=T/(k+'_measure.json');q=J(mf);p=q['store']
  if 'componentTest'in q:
   detail=q['componentTest'];assert detail['script']==sha(B/detail['program'])
   assert all(sha(B/t)==u for t,u in detail['sources'].items())
   assert q['project']==j['project'] and q['layout']==j['layout'] and not q['issues']
   assert not any(q[t]for t in ('hits','narrow','missed','floor_issues'))
   assert not any(p[t]for t in ('hits','narrow','missed','gaps','obstructions'))
   assert len(p['contacts'])==p['blocked'] and len(q['block_hits'])==q['blocked']
   o['grid']=dict(file=doc(mf),bed=[q['standing'],q['neighbours'],q['blocked'],q['min_distance']],store=[p['standing'],p['neighbours'],p['blocked'],p['minimum']],component=detail)
   print(k,'grid',o['grid']['bed'],o['grid']['store'])
  print('measure',k, bool(o.get('grid')))
  out[k]=o
 a=J(W/'stoveDetail50.json')
 assert a['project']==out[states[0]]['project'] and a['program']==sha(W/'stove50.py')
 assert all(meshes[0][n][4]==h for n,h in a['selected'].items())
 routes=[p['pose']['approach']for p in a['pots'].values()]+[a['route']['parallel'],a['route']['turn']]
 assert all(not q['contact'] and q['support']>=20 and q['rays']==24 for path in routes for q in path)
 assert all(not p['pose']['pose']['contact'] and p['pose']['pose']['support']==24 and not any(row[1]for row in p['lifts'] if row[0]>=.006) for p in a['pots'].values())
 out['kitchen_detail']=dict(file=doc(W/'stoveDetail50.json'),approachThenParallelThenTurns=[dict(n=len(path),minSupport=min(q['support']for q in path),surfaceWarnings=sum(q['support']<22 for q in path),collisions=sum(bool(q['contact'])for q in path),warningMaterials=sorted(set(a for q in path if q['support']<22 for a in q['ground'])))for path in routes])
 print('kitchen',[(t['n'],t['minSupport'],t['collisions'])for t in out['kitchen_detail']['approachThenParallelThenTurns']])
 refs=J(W/'scope50.json')
 assert len(refs['tables'])==13
 assert len(J(W/'photosrefs.json'))==65
 for name,q in refs['tables'].items():
  for r in [*q['source'].values(),q['camera'],*q['photos']]:assert sha(Path(r['path']))==r['sha256']
  assert [v['id']for v in q['criteria']]==[2,6]
 assert J(W/'explicit_checks.json')==dict(sync_agent_config=0,check_agent_skills=0,workflow_catalog=0,followup=0)
 save('integrity50.json',out)
if __name__=='__main__':profile()
