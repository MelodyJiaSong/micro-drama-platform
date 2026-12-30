"""原作业输入输出和新增的定点证据。对两态逐文件验 SHA，保留失败候选检查。"""
from source46 import *
def check(k):
 project=sha(T/(k+'_689.blend'));layout=sha(T/(k+'_layout.json'))
 def read(n):
  f=T/(k+'_'+n+'.json');x=J(f)
  assert project==x['project'] and x.get('layout',layout)==layout,n
  return x
 rooms={};actors={};allcount=0
 for r in ('inn','bed','store','lower','annex','linklower','linkannex','kitchen','loft','middle','west','hall','sickbed','branch'):
  n=('blocking_'if r=='sickbed'else'actor_')+r;f=T/(k+'_'+n+'.json');a=read(n);p=J(M/f.name)
  assert a['poses']==len(a['trace']) and not a['intersections']and not a['ground']
  if r!='sickbed':
   assert a['prototype']==sha(B/'body691.py') and a['program']==sha(B/'actors692.py') and len(a['trace'])==len(a['boots'])
   assert a['routes729']==sha(B/('pathsFine729.py'if r=='inn'else'pathsCorner729.py'))and a['baseRoutes']==sha(B/'paths729.py')
  allcount+=a['poses'];actors[r]=a
  rooms[r]=dict(data=doc(f),poses=a['poses'],sameTrace=a['trace']==p['trace'],sameSole=a.get('boots')==p.get('boots'),basePart=a['trace'][:p['poses']]==p['trace'],baseSole=a.get('boots',[])[:p['poses']]==p.get('boots',[]),standing=a['standing'],shoulder=a['shoulder'])
 a=actors['inn'];exits={}
 for name in ('门石向东南穿篱到横街','门石向东穿街口'):
  sel=[(i,t)for i,t in enumerate(a['trace']) if t[0]==name];soles=[a['boots'][i]for i,t in sel]
  exits[name]=dict(first=sel[0],last=sel[-1],walk=sum(t[1]=='走位'for i,t in sel),turn=sum(t[1]=='回身'for i,t in sel),minHeel=min(min(t[:2])for t in soles),floorSpan=[min(min(t[2:4])for t in soles),max(max(t[2:4])for t in soles)],maxFootDifference=max(abs(t[2]-t[3])for t in soles))
 former=next(p for p in sorted((T/'traces729').glob(k+'_*.json'))if p.name[len(k)+1:len(k)+7]not in ('after_','routef'))
 old=J(former);hits=old['intersections'];assert hits and old['project']==project
 alt=[q for q in old['trace']if q[0]!='门石向东南穿篱到横街'];assert alt==[q for q in a['trace']if q[0]!='门石向东南穿篱到横街']
 print(k,'actor',allcount,[(r,v['basePart'],v['baseSole'])for r,v in rooms.items()if not v['sameTrace']or not v['sameSole']],'oldHits',len(hits),hits[:1],exits,flush=True)
 cg=read('camera_clearance');paths=cg['paths'];tr=read('through');plate=read('sweep729');gl=read('gallery')
 assert all(v==sha(T/n)for n,v in cg['sources'].items())and cg['program']==sha(B/'travel698.py')
 assert not tr['contacts']and not tr['incomplete']and len(tr['measurements'])==21
 assert plate['program']==sha(B/'motion729.py') and not any(v['hits']for v in plate['components'].values())
 assert gl['program']==sha(B/'gallery694.py')and gl['prototype']==sha(B/'body691.py') and not gl['contacts']
 assert all(v==sha(T/(k+'_'+(''if n=='through'else'actor_')+n+'.json'))for n,v in gl['sources'].items())
 rows=[(e['minFree'],t['name'],e['height'],e['clear'])for t in paths for e in t['heights']]
 assert all(t[3] for t in rows)
 for name in exits:exits[name]['rig']=next(t['heights']for t in paths if t['name']==name)
 def index(lines):
  result={};times=collections.Counter()
  for line in lines:
   label=line['origin']+'|'+line['name']
   times[label]+=1;result[label+'|'+str(times[label])]=line
  return result
 oldpaths=index(J(M/(k+'_camera_clearance.json'))['paths']);latest=index(paths);newlabels=list(n for n in latest if n not in oldpaths)
 assert len(newlabels)==2 and all(n in latest for n in oldpaths)
 change={n:dict(fields=[s for s in latest[n]if latest[n][s]!=b[s]],newMin=[v['minFree']for v in latest[n]['heights']],prevMin=[v['minFree'] for v in b['heights']])for n,b in oldpaths.items()if b!=latest[n]}
 cams=dict(sourceOK=True,lines=len(paths),samples=len(rows),least=min(rows),new=newlabels,changed=change)
 print('camera',len(change),[n for n,h in change.items()if h['newMin']!=h['prevMin']],'sweep',len(plate['components']),sum(t['samples']for t in plate['components'].values()),flush=True)
 obj=read('desk729');hall=actors['hall'];pos=hall['trace'][obj['entry']];assert obj['script']==sha(B/'deskReach729.py')and obj['prototype']==sha(B/'body691.py')and obj['source']==sha(T/(k+'_actor_hall.json'))
 assert obj['avoid']['obstacle']
 mesh=J(W/f'm46_{k}_mesh.json')if (W/f'm46_{k}_mesh.json').is_file()else None
 log={}
 for r in obj['reach']:
  target=r['target'];name,gap,tip,end,length=r['nearest'];seq=r['poses']
  assert len(seq)==37 and not any(q['obstacle']for q in seq)
  assert all(len(y)==12 for q in seq for y in q['sole'])
  assert math.dist(seq[0]['origin'][:2],pos[2:4])<.0001 and abs(seq[0]['yaw']-pos[5])<.0001
  assert abs(math.dist(tip,end)-gap)<.0001 and abs(math.dist(seq[-1]['shoulder'],end)-length)<.0001
  if mesh:
   box=mesh[name];assert all(lo-.0002<=p<=hi+.0002 for p,lo,hi in zip(end,*box[:2]))
  jumps=[b['backDegrees']-a['backDegrees']for a,b in zip(seq,seq[1:])]
  log[target]=dict(name=name,goal=end,tip=tip,gap=gap,length=length,origin=seq[-1]['origin'],angle=math.degrees(seq[-1]['yaw']),samples=len(seq),soleCount=sum(len(v)for t in seq for v in t['sole']),largestFootDeviation=max(max(t['sole'][0]+t['sole'][1])-min(t['sole'][0]+t['sole'][1])for t in seq),leftArmChange=max(jumps),leftArmStop=[seq[-1]['backDegrees'],seq[-1]['outDegrees']],confirmedMesh=mesh is not None)
 counter=read('counter')
 assert counter['source']==obj['source']and not any(t['contacts']for t in counter['reach'])
 visible=[q for b in counter['views'].values() for q in b['targets']]
 assert all(not t['occluder']and all(.012<=q<=.988 for q in t['frame'][:2])for t in visible)
 info=dict(start=pos,disallowed=obj['avoid']['obstacle'],reach=log,walk=len(counter['walk']),turns=counter['turns'],minimum=min(t['w']for t in counter['probes']),tips=counter['reach'][-1],targets=len(visible),views=len(counter['views']))
 print('counter',info,flush=True)
 save(k+'_accept46.json',dict(project=project,layout=layout,actors=rooms,poses=allcount,southCorrection=dict(previous=doc(former),collisions=hits,othersSame=True),exits=exits,camera=cams,measurements=len(tr['measurements']),sweep=dict(pieces=len(plate['components']),samples=sum(v['samples']for v in plate['components'].values())),gallery={l:len(v)for l,v in gl['tests'].items()},desk=info))
def soles(k):
 routes=J(W/f'm46_{k}_routes.json');mesh=J(W/f'm46_{k}_mesh.json')
 report={}
 for name,seq in routes['lines'].items():
  ground=[d for d in seq if d['point'][2]<-.035]
  probes=[p for t in seq for p in t['poses']]+routes['turns'][name]
  flagged=[p for p in probes if any(f[1]-f[0]>.043 for f in p['feet'])]
  notes=[]
  for t in flagged:
   low={n:w for n,w in t['ground'].items() if n in ['庭前灰缝','南口路芯','墙脚地坪']}
   notes.append(dict(xy=t['base'][:2],low=low,highCount=24-sum(low.values()),samples=t['feet'],surfaces=t['ground']))
  groups=collections.Counter(n for t in notes for n in t['low'])
  out=dict(lowCenterRay=len(ground),centerSamples=[[d['point'],d['ground'][1]]for d in ground],largeGap=len(notes),lowBy=groups,unexplained=[t for t in notes if not t['low']],minOutsideLow=min(t['highCount']for t in notes),maxPairedSupportDrop=max(abs(t['feet'][0][1]-t['feet'][1][1])for t in probes),samples=notes)
  report[name]=out;print(k,'grout',name,len(ground),len(notes),groups,len(out['unexplained']),out['minOutsideLow'],out['maxPairedSupportDrop'],flush=True)
 report['aabbGaps']={src+' / '+dst:round(mesh[src][0][1]-mesh[dst][1][1],6) for src,dst in [('青石街砖.039','青石街砖.065'),('南口路面.067','南口路面.072')]}
 save(k+'_feet46.json',report)
if __name__=='__main__':
 for k in ['yuhang','yuhang_after']:
  check(k)
  if (W/f'm46_{k}_routes.json').exists():soles(k)

