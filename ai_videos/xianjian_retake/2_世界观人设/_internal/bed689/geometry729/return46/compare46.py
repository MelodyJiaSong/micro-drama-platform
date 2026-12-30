"""逐项比较已冻结的 m43、m46 实测和两态的局部网格。"""
from source46 import *
def boxOverlap(v,box):
 return all(hi>=a and lo<=b for lo,hi,(a,b)in zip(v[0],v[1],box))
def diff(old,new):
 return {n:[old.get(n),new.get(n)] for n in sorted(set(old)|set(new)) if old.get(n)!=new.get(n)}
def sqdist(p,q):return round(math.dist(p,q),7)
def delta(k):
 old=J(G/f'm43_{k}_mesh.json');new=J(W/f'm46_{k}_mesh.json');b=J(W/f'm46_{k}_base.json');b0=J(G/f'm43_{k}_base.json')
 spec=J(T/(k+'_daylight.json'))
 assert b['project']==spec['project']==sha(T/(k+'_689.blend')) and b['layout']==spec['desk']==sha(T/(k+'_layout.json')) and b['body']==sha(B/'body691.py')
 assert b0['project']==sha(M/(k+'_689.blend')) and b0['layout']==sha(M/(k+'_layout.json'))
 assert all(v==sha(T/n)for n,v in spec['packs'].items())
 oldbounds=((-16.7,16.9),(-30,7.5),(-.45,13))
 new0={n:v for n,v in new.items()if boxOverlap(v,oldbounds)}
 delta=diff(old,new0)
 def local(u,v,reg):
  aa={n:e for n,e in u.items() if boxOverlap(e,reg)}
  bb={n:e for n,e in v.items() if boxOverlap(e,reg)}
  a=collections.Counter(t[4]for t in aa.values());z=collections.Counter(t[4]for t in bb.values())
  def missing(x,c):
   c=c.copy();ids={}
   for n,v in x.items():
    if c[v[4]]>0:c[v[4]]-=1
    else:ids[n]=v[:2]
   return ids
  return dict(box=reg,old=len(aa),new=len(bb),missing=missing(aa,z),introduced=missing(bb,a))
 regions={
  'house':[(-16.45,13.41),(-12.44,6.49),(-.19,9.37)],
  'hall':[(-5.88,12.775),(-12.67,-1.92),(-.19,3.54)],
  'desk':[(-5.40,-1.63),(-12.06,-8.96),(-.32,2.32)],
  'loft':[(-10.47,12.53),(-12.58,-.4),(3.39,7.09)],
  'stairs':[(-9.56,-.94),(-3.73,-1.92),(-.12,6.8)],
  'west':[(-9.98,-2.52),(-1.95,5.99),(3.59,6.97)],
  'middle':[(-2.52,5.01),(-1.95,5.99),(3.59,6.97)],
  'bed':[(5.01,12.49),(-1.9,5.99),(3.59,6.97)],
  'sickbed':[(-1.98,7.06),(-1.7,5.99),(-.012,3.33)],
  'store':[(7.08,12.5),(-1.9,6),(-.1,3.4)],
  'hatch':[(7.035,10.17),(3.395,6.015),(-.23,5.8)],
  'annex':[(-7.89,-2.02),(-1.92,6),(-.143,3.53)],
  'lower':[(-15.12,-7.92),(-1.92,6),(-.143,3.53)],
  'kitchen':[(-15.32,-5.93),(-12.15,-1.85),(-.17,3.38)],
  'inn':[(-16.7,16.9),(-29.9,-12.42),(-.45,11)]}
 scope={r:local(old,new0,bb)for r,bb in regions.items()}
 controls=diff(b0['controls'],b['controls']);anchors=diff(b0['anchors'],b['anchors']);raw=diff(b0['raw_cams'],b['raw_cams'])
 l0=J(M/(k+'_layout.json'));l=J(T/(k+'_layout.json'))
 va={r:diff(l0[r]['views'],l[r]['views'])for r in l};aa={r:diff(l0[r]['anchors'],l[r]['anchors']) for r in l}
 print(k,'mesh',len(old),len(new),len(new0),'names',len(delta),'ctrl',len(controls),'anchors',list(anchors),'raw',list(raw),'view delta',{n:list(x)for n,x in va.items()if x},'layout anchors',{n:list(x)for n,x in aa.items()if x},flush=True)
 print('regional',[(n,len(e['missing']),len(e['introduced']),list(e['introduced'])[:4])for n,e in scope.items()if e['introduced']or e['missing']],flush=True)
 print('modules',{n:(v==sha(M/n))for n,v in spec['packs'].items()},'scales',b['units'],b['scale'],flush=True)
 save(k+'_delta46.json',dict(revision='m46',project=b['project'],source=b0['project'],projectScale=b['scale'],units=b['units'],cameras=len(b['raw_cams']),links=b['links'],projectCount=b['count'],sourceCount=b0['count'],meshes=dict(source=len(old),full=len(new),matchedRegion=len(new0),extent=oldbounds,triangles=sum(v[3]for v in new.values()),changed=delta),scope=scope,controls=controls,anchors=anchors,camerasChanged=raw,viewDefinitions=va,anchorDefinitions=aa))
def optics(k):
 eye=J(W/f'm46_{k}_cameras.json');old=J(G/f'm43_{k}_cameras.json');cross=J(W/f'm46_{k}_cross.json');prev=J(G/f'm43_{k}_cross.json')
 for ev in [eye,cross]:
  assert ev['project']==sha(T/(k+'_689.blend'))and ev['layout']==sha(T/(k+'_layout.json'))
 current={};dif={};rig={}
 for r,group in eye['views'].items():
  for label,v in group.items():
   name=r+'/'+label;before=old['views'][r][label]
   current[name]={a:v[a]for a in ('camera','type','body','clip','frameNearest','eyeDelta','targetDelta','lensOrScaleDelta','underHalf','axis','far')}
   if before!=v:dif[name]=diff(before,v)
 per=[q for q in current.values()if q['type']=='PERSP']
 issues={n:t for n,t in current.items() if max(t['eyeDelta'],t['targetDelta'],t['lensOrScaleDelta'])>.001 or t['type']=='PERSP' and (t['body'][0]<.16 or t['underHalf']>0)}
 for name,r in eye['rig'].items():
  rig[name]=dict(count=r['count'],minBodyMargin=min((v['headMargin']for v in r.get('shots',{}).values()if v),default=None),rays={n:v['visible']if v else None for n,v in r.get('shots',{}).items()})
 gates={n:[v['width'][-1],v['head'][3],len([p for p in v['poses']if p['contact']or p['missing']])]for n,v in cross['entries'].items()}
 print('CAMS',k,len(per),min([v['body'][0],v['camera']]for v in per),issues,'rig',[(n,e)for n,e in rig.items() if e['count']<4],flush=True)
 print('CAM VIEWS differing',[(n,list(v))for n,v in dif.items()][:9],flush=True)
 print('sections',[(n,list(diff(prev[n],cross[n])))for n in ('entries','section','landing')if prev[n]!=cross[n]],'stairs diff',prev['stairs']!=cross['stairs'],'gates',gates,flush=True)
 save(k+'_optics46.json',dict(project=eye['project'],cameras=current,delta=dif,invalid=issues,rig=rig,ports=gates,stairsSame=prev['stairs']==cross['stairs'],gatesSame=prev['entries']==cross['entries']))
def routes(k):
 ev=J(W/f'm46_{k}_routes.json')
 assert ev['project']==sha(T/(k+'_689.blend')) and ev['layout']==sha(T/(k+'_layout.json')) and ev['program']==sha(W/'routes.py')
 def stats(poses):
  hits=[dict(base=p['base'],contact=p['contact'],missing=p['missing'])for p in poses if p['missing']or p['contact']]
  return dict(total=len(poses),issues=hits,finish=poses[-1]['base'],minFootSamples=min([a[2]if a else 0 for p in poses for a in p['feet']]),maxFootSlope=max([a[1]-a[0]for p in poses for a in p['feet'] if a]))
 out={}
 for route,seq in ev['lines'].items():
  s=out[route]=dict(positions=len(seq),walk=stats([p for r in seq for p in r['poses']]),turn=stats(ev['turns'][route]),width=min([q['narrow'],q['point']]for q in seq),left=min([q['left'][2],q['point']]for q in seq),right=min([q['right'][3],q['point']]for q in seq),head=min([q['ceiling'],q['point']]for q in seq),camera=min([v[1],v[2],v[0],q['point']]for q in seq for v in q['cam']),floor=[min(t['point'][2]for t in seq),max(t['point'][2]for t in seq)],maxRise=max(abs(t1['point'][2]-t2['point'][2])for t1,t2 in zip(seq,seq[1:])),noFloor=[q['point']for q in seq if q['ground'][0]is None],sections=[dict(center=p,width=v['width'],head=v['head'],bad=[q['contact']for q in v['poses']if q['contact']or q['missing']])for p,v in ev['sections'][route]])
  print('ROUTES',k,route,{n:e for n,e in s.items() if n!='sections'},'sections',[(t['center'],t['width'][4],t['head'][3])for t in s['sections']],flush=True)
 for n in ('counter','thresholds'):
  out[n]={name:stats(lst)for name,lst in ev[n].items()}
  print(n,[(x,len(v['issues']))for x,v in out[n].items()],flush=True)
 save(k+'_road46.json',out)
if __name__=='__main__':
 for k in ('yuhang','yuhang_after'):
  for func,suffix in [(delta,'mesh'),(optics,'cameras'),(routes,'routes')]:
   if (W/f'm46_{k}_{suffix}.json').is_file():func(k)

