from pathlib import Path
import json,hashlib,math,sys,collections
from PIL import Image
R=Path(__file__).resolve().parent
B=R.parents[1];P=B.parents[2]; M=B/'m50';G=R/'game';old=B/'interiors729'
J=lambda f:json.loads(f.read_text('utf8'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
references=J(old/'reference.json')['files']
visual=J(R/'viewcheck.json')
acceptance=J(M/'v2/acceptance.json')
files=set()
def used(f):
 files.add(f.resolve());return f
def inp(f):return J(used(f))
def test(x,comment):
 if not x:raise ValueError(comment)
data={'rooms':{},'replay':{},'states':{},'checks':{},'probe':{},'legacy':{}}
for f in G.glob('walkable*.json'):
 v=inp(f); k=f.stem[9:]; e=v['exits'];seen=set(map(tuple,v['seen']))
 data['replay'][k]=dict(map=v['map'],positions=len(seen),blocked=len(v['blocked']),exits=e,trace=len(v['trace']),warmup=v['warmup'],checkpoint=v['checkpoint'],sha=v['sha'])
 test(sha(used(P/v['checkpoint']))==v['sha'],v['checkpoint'])
 if k in ('kitchen','hall'):
  off=(85,58)if k=='kitchen'else(129,54)
  data['replay'][k]['boundary']={'xy':off,'at':off in seen,'northInAccessibleSet':(off[0],off[1]-1)in seen,'northTestedAsBlocked': [off[0],off[1]-1]in v['blocked']}
frames=0;routes=0
for f in G.glob('*/walk.json'):
 v=inp(f);routes+=1
 for q in v:
  test(sha(used(f.parent/q['frame']))==q['sha256'],f)
  test((q['x']+2*q['y'])/32==q['u'] and (2*q['y']-q['x'])/32==q['v'],f)
  frames+=1
data['checks']['PAL']={'routes':routes,'frames':frames,'failedOptional':['event398','cue398']}
for name in ('hall','loft'):
 x,y=(J(G/f'walkable_{a}{name}.json')for a in ('','post'))
 data['checks'][name+'states']=dict(sameCells=x['seen']==y['seen'],sameBlocked=x['blocked']==y['blocked'],oldExits=x['exits'],newExits=y['exits'])
for state in ['yuhang','yuhang_after']:
 actual=inp(R/(state+'_actual.json'))
 project=used(M/(state+'_689.blend')); layoutfile=used(M/(state+'_layout.json'))
 layout=J(layoutfile); prior=inp(old/('m42_'+state+'_source.json'))
 test(actual['project']==sha(project)==acceptance['projects'][state]['project']['sha256'],state)
 test(actual['layout']==sha(layoutfile)==acceptance['projects'][state]['layout']['sha256'],state)
 test(sha(used(B/'m42'/(state+'_689.blend')))==prior['project_sha'] and sha(used(B/'m42'/(state+'_layout.json')))==prior['layout_sha'],state+'42')
 data['states'][state]=dict(project=actual['project'],layout=actual['layout'])
 data['legacy'][state]=dict(project=prior['project_sha'],layout=prior['layout_sha'])
 for k in ['daylight','state','counter','slot','through','leaves','sweep729']:
  f=M/(state+'_'+k+'.json')
  x=inp(f)
  if 'project' in x:test(x['project']==actual['project'],f)
  if 'layout' in x:test(x['layout']==actual['layout'],f)
 for n in [1,2]:
  f=M/'inspection'/('atlas_'+state)/('floor'+str(n)+'.json');t=inp(f);image=used(f.with_suffix('.jpg'))
  test(t['project']==actual['project'] and t['layout']==actual['layout'],f)
  if 'image' in t:test(sha(image)==t['image'],f)
  for k,z in t['source'].items():test(sha(used(M/k))==z,k)
 m=inp(M/(state+'_finish.json')); test(sha(M/(state+'_finish.json'))==acceptance['projects'][state]['materials']['sha256'],'finish')
 for n,rec in actual['anchors'].items():
  key=state+'/'+n; prev=prior['anchors'][n]; adjusted=n+('After' if state.endswith('after') else '')
  d=data['rooms'][key]={'fixtureCount':len(rec),'changedBBoxes':[],'changedAnchorXYZ':[],'changedPhotos':[],'views':{},'material':{}}
  for a,v in rec.items():
   o=v['actual'];test(o and not o['hide_render'] or o['id'].startswith('暗板'),(key,a))
   if a not in prev or o['bbox']!=prev[a]['data'][:2]:d['changedBBoxes'].append(a)
   if a not in prev or o['pos']!=prev[a]['data'][2]:d['changedAnchorXYZ'].append(a)
   for nm in o['material']:
    mats=actual['materials'];mat=mats.get(nm) or next((u for k,u in mats.items()if k.endswith('/'+nm)),None)
    if mat and 'nodes'in mat:d['material'][nm]=dict(bump=mat['nodes'].get('BUMP',0),noise=mat['nodes'].get('TEX_NOISE',0),connected=sorted({i[3]for i in mat['links']if i[3]in ['Base Color','Roughness','Normal','Metallic']}))
  for a,v in actual['cameras'][n].items():
   test(v and v['errorXYZ']<.001 and v['cosTarget']>.9999,(key,a))
   pose=layout[n]['views'][a];q=visual[state+'_'+n][a];photo=q['photo'];test(sha(used(B/photo['path']))==photo['sha256'],(key,a,'photo'))
   oldref=next(x for x in references[adjusted]if Path(x['path']).stem==a)
   if oldref['sha']!=photo['sha256']:d['changedPhotos'].append(a)
   i=q.get('inspection')
   if i:
    f=used(B/i['path']);receipt=inp(f.with_suffix('.receipt.json'))
    test(receipt['image']==sha(f)==i['sha256'] and receipt['project']==actual['project'],f)
    test(receipt['view']==pose and v['id']==pose['camera'],(key,a,'pose'))
   d['views'][a]=dict(camera=v['id'],cosTarget=v['cosTarget'],diff=v['errorXYZ'],photo=photo['path'],survey=i and i['path'],luma=[photo['p5_50_95'],i and i['p5_50_95']],dark=[photo['lt10'],i and i['lt10']])
  path=used(Path(acceptance['tables'][key]['cameras']['path']));test(sha(path)==acceptance['tables'][key]['cameras']['sha256'],path)
  f=M/(state+('_blocking_sickbed'if n=='sickbed'else'_actor_'+n)+'.json')
  walk=inp(f)
  test(walk['project']==actual['project']and walk['layout']==actual['layout']and not walk['intersections']and not walk['ground'],f)
  d['poses']=walk['poses'];d['stature']=walk['standing'];d['shoulder']=walk['shoulder'];d['first']=walk['trace'][0];d['last']=walk['trace'][-1]
  print(key,d['fixtureCount'],'bbox',d['changedBBoxes'],'pos',d['changedAnchorXYZ'],'photos',d['changedPhotos'],'views',sum(bool(v['survey'])for v in d['views'].values()))
 props={o['id']:o for o in actual['props']}
 group=lambda stem:[x for n,x in props.items()if n.startswith(stem)and not x['hide_render']]
 back=group('黑陶酒坛')
 cut=collections.Counter(o['pos'][2]for o in back)
 seat=props['座面.016']
 data['probe'][state]=dict(rearJars=cut,storeJars=len(group('卧 · 陶酒坛')),cups=[o['pos']for o in group('中席茶杯')],spilled=[o['pos']for o in group('泼茶')],fallenCup=[o['pos']for o in group('翻茶杯')],seat=seat,railPots=[props[f'陶盆.0{i}']['pos']for i in (13,14,15)],floorPots=[props[f'陶盆.00{i}']['pos']for i in (6,7)])
 table=J(M/(state+'_state.json'))
 data['probe'][state]['tableContact']=[(q['name'],q['minZ'],q['contacts'])for q in table['props']]
 if state.endswith('after'):
  (x1,y1,z1),(x2,y2,z2)=seat['bbox']
  data['probe'][state]['eastDistance']=round(3.4-x2,5)
  data['probe'][state]['southDistance']=round(y1+8.44,5)
  f=used(M/'inspection/house_yuhang_after/hall_diagonal.jpg');t=inp(f.with_suffix('.receipt.json'))
  test(t['project']==actual['project'] and t['image']==sha(f),f)
  data['probe'][state]['alternateWide']=t['view']
 f=used(M/('inspection/house_'+state+'/loft_front.jpg'))
 im=Image.open(f).convert('L');hist=im.crop((1020,90,1440,715)).histogram()
 data['probe'][state]['loftDarkPixels']={'roi':[1020,90,1440,715],'lt5':sum(hist[:5]),'lt10':sum(hist[:10]),'total':sum(hist)}
 print(state,data['probe'][state])
for k in ['desk729','actor_linklower','actor_linkannex']:
 v=inp(M/('yuhang_'+k+'.json'));test(v['project']==data['states']['yuhang']['project'],k)
print('PAL',data['checks']['PAL'],data['checks']['hallstates']['sameCells'],data['checks']['loftstates']['sameCells'])
data['sources']=[f.relative_to(Path.cwd()).as_posix()for f in sorted(files)]
(R/'checked.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
