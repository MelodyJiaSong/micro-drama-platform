from pathlib import Path
from collections import Counter
import json,hashlib,math,re,sys
W=Path(__file__).resolve().parent;B=W.parents[1]
def load(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(k,o):(W/k).write_text(json.dumps(o,ensure_ascii=False,indent=1),'utf8')
def dig(o):return hashlib.sha256(json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def diff(x,y):
 left=sorted(set(x)-set(y)); right=sorted(set(y)-set(x))
 changed=sorted(k for k in x if k in y and x[k]!=y[k])
 return dict(old=len(x),new=len(y),unchanged=len(x)-len(left)-len(changed),lost=left,added=right,changed=changed)
def cuboid(a,b):
 return round(math.sqrt(sum(max(0,max(a[0][j],b[0][j])-min(a[1][j],b[1][j]))**2 for j in range(3))),5)
def relevant(o):
 return any(('inn · ' in c or c.startswith(('事件86','事件87','逍 · 15 借景','hall · 庭门与格窗'))) for c in o[8])
def abr(o):return o[:5]+o[6:8]
def panel(x):
 return {k:z for k,z in x.items() if relevant(z)}
def paths(x):
 result={}
 for a in x['trace']:
  key=a[0]
  if key not in result:result[key]=dict(n=0,start=a[2:4],end=None)
  result[key]['n']+=1;result[key]['end']=a[2:4]
 return result
def keyposes(d):
 return {n:z for n,z in d.items() if re.fullmatch(r'井石苔痕|汲水桶|提梁|提梁手握|洗衣桶|洗衣盆(\.00[12])?|洗衣布(\.001)?|盆中水(\.001)?|水面|院东木桶|井绳|庭门地槛|门石|素纱灯(\.001)?|晾衣竿|晾布(\.001)?|西舍 · [南北]扇|口沿横竹[甲乙]|东街压口条石|对门深影|横匾|门边储水缸|大陶缸',n)}
def check(tag,rev):
 p=B/rev; t=load(W/(rev+'_'+tag+'.json')); o=t['objects']
 assert sha(p/(tag+'_689.blend'))==t['sha256']
 assert sha(p/(tag+'_layout.json'))==t['layout']
 outer=panel(o); keys=keyposes(o)
 group={str(i):[n for n,z in o.items() if any(c.startswith('事件'+str(i))for c in z[8])]for i in [86,87]}
 positions={n:abr(z)for n,z in keys.items()}
 visible=all(not o[k][6] and len(o[k][8])==1 for ns in group.values() for k in ns)
 print(rev,tag,len(outer),len(keys),[len(z)for z in group.values()],visible)
 saved=dict(project=t['sha256'],layout=t['layout'],n=len(o),outer=len(outer),outerHash=dig(outer),groups=group,groupExclusiveVisible=visible,key=positions,mesh={k:z[5] for k,z in keys.items()})
 if rev=='m50':
  files={f:load(p/(tag+'_'+f+'.json'))for f in ['actor_inn','actor_branch','sweep729']}
  for k,v in files.items():
   assert v['project']==t['sha256'],k
   if k.startswith('actor'):
    assert v['layout']==t['layout']
    saved[k]=dict(samples=v['samples'],standing=v['standing'],shoulder=v['shoulder'],poses=v['poses'],ground=v['ground'],collide=v['intersections'],paths=paths(v),distance=v.get('distances'))
   else:saved['westDoor']={n:w for n,w in v['components'].items() if n.startswith('西舍')}
  anchors=load(p/'yuhang_layout.json')['inn']['anchors']; saved['anchors']={k:(None if v[0] not in o else round(math.dist(v[1:4],o[v[0]][2]),5))for k,v in anchors.items()}
  print('anchors m',[(k,v) for k,v in saved['anchors'].items()if v is None or v>0.0001])
  saved['distancesAABB']={k+' & '+z:cuboid(o[k],o[z])for k,z in [('洗衣盆.001','洗衣桶'),('洗衣盆.001','洗衣盆'),('洗衣盆.002','院东木桶'),('提梁手握','提梁'),('提梁','汲水桶'),('井绳','汲水桶'),('洗衣布','洗衣盆'),('洗衣布.001','洗衣盆.001')]}
  saved['adjacentAABB']={}
  saved['footprintAABB']={}
  for k in ('洗衣盆.001','洗衣盆','洗衣盆.002','院东木桶','洗衣桶','汲水桶'):
   z=o[k]
   points=[(abs(z[0][2]-a[1][2]),n,round(z[0][2]-a[1][2],6)) for n,a in o.items() if n.startswith(('叠砌井砖','青石街砖','门前青石','院中青砖')) and a[0][0]<=z[2][0]<=a[1][0] and a[0][1]<=z[2][1]<=a[1][1]]
   saved['adjacentAABB'][k]=[x[1:]for x in sorted(points)[:2]]
   saved['footprintAABB'][k]={n:round(z[0][2]-a[1][2],6)for n,a in o.items()if n.startswith(('叠砌井砖','青石街砖','门前青石','院中青砖')) and abs(z[0][2]-a[1][2])<.025 and all(a[0][j]<z[1][j] and a[1][j]>z[0][j]for j in (0,1))}
  print('gaps',saved['distancesAABB'],saved['adjacentAABB'])
  print('profiles',[(n,saved[n]['poses'],list(saved[n]['paths']),len(saved[n]['collide']),len(saved[n]['ground']))for n in ['actor_inn','actor_branch']])
  print('door',[(n,z['samples'],z['hits'])for n,z in saved['westDoor'].items()])
  if tag=='yuhang':
   photos=load(p/'selection.json')['inn']; gen={r['path']:r for r in load(p/'photo729.json') if r.get('room')=='inn'}; tablet=load(p/'v2/acceptance.json')['tables']['yuhang/inn']
   for f,z in zip(photos,tablet['photos']):
    assert sha(B/f)==gen[f]['sha256']==z['sha256']
    assert gen[f]['id']==z['request']
   saved['views']={}
   for name,r in load(p/'yuhang_innviews.json').items():
    cam=t['cameras'].get(r['camera'])
    if not cam: saved['views'][name]=None;continue
    axis=[(y-x)/math.dist(r['target'],r['eye']) for x,y in zip(r['eye'],r['target'])]
    saved['views'][name]=[math.dist(cam['eye'],r['eye']),math.dist(cam['axis'],axis),abs(cam['lens']-r['lens'])]
   print('view deltas',[(k,z)for k,z in saved['views'].items() if z is None or max(z)>.0001])
 return t,saved
R={}
for rev in ['m50','m46']:
 if not all((W/(rev+'_'+t+'.json')).exists() for t in ['yuhang','yuhang_after']):continue
 states={}
 R[rev]={}
 for t in ['yuhang','yuhang_after']:
  states[t],R[rev][t]=check(t,rev)
 a,c=states.values();R[rev]['delta']={}
 for label,m,n in [('all',a['objects'],c['objects']),('outer',panel(a['objects']),panel(c['objects'])),('props',keyposes(a['objects']),keyposes(c['objects'])),('materials',a['materials'],c['materials']),('lights',a['lights'],c['lights'])]:
  diff0=diff(m,n); R[rev]['delta'][label]=diff0
  print(rev,'delta',label,[(k,len(v) if isinstance(v,list) else v)for k,v in diff0.items()],diff0['changed'][:4])
 R[rev]['shared']={k:a[k]==c[k]for k in ['world','settings','libraries','scale']}
 R[rev]['lightingComparison']={'equalValues':sorted(map(str,a['lights'].values()))==sorted(map(str,c['lights'].values())),'collectionDiff':{k:[a['objects'][k][8],c['objects'][k][8]] for k in R[rev]['delta']['all']['changed'] if k in a['lights']}}
 print(rev,'shared',R[rev]['shared'])
 if rev=='m50': main=a
 if rev=='m46':
  R['revisions']={}
  for label,m,n in [('outer',panel(a['objects']),panel(main['objects'])),('props',keyposes(a['objects']),keyposes(main['objects'])),('materials',a['materials'],main['materials']),('lights',a['lights'],main['lights'])]:
   dd=diff(m,n);R['revisions'][label]=dd
   print('edits',label,[len(y)for y in [dd['lost'],dd['added'],dd['changed']]],dd['changed'][:5])
  R['originShift']={k:math.dist(m[2],main['objects'][k][2]) for k,m in keyposes(a['objects']).items() if k in main['objects']}
  print('shift',[(k,v)for k,v in R['originShift'].items()if v>0.0001])
  print('bounds',[(k,v[:2],main['objects'][k][:2])for k,v in keyposes(a['objects']).items()if k in main['objects'] and v[:2]!=main['objects'][k][:2]])
game={}
for f in sorted((W/'game').glob('*/walk.json')):
 log=load(f);assert all(sha(f.parent/z['frame'])==z['sha256']for z in log)
 game[f.parent.name]=dict(count=len(log),scene_grid=[[z['map'],z['u'],z['v']]for z in log],step=[z['seq']for z in log])
R['game']=dict(legs=len(game),frames=sum(z['count']for z in game.values()),set=game)
print('game',len(game),R['game']['frames'])
put('measurements.json',R)
