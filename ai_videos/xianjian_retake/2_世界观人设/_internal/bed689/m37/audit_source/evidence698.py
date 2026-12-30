"""将资产图、打开实测、可移云台净空和材质指纹锁至同版整楼工程。"""
from catalog698 import *
import math,collections
KEY_SPACES={'bed','store','sickbed','inn','kitchen','hall','loft'}
def minimum(card):return 3 if card in KEY_SPACES else 2
def lights(group):
 return collections.Counter(json.dumps({k:v for k,v in row.items()if k!='name'},sort_keys=True)for row in group)
def aperture(m,k,sig,layout):
 f=m/(k+'_aperture_first.json')
 a=read(f)
 assert a['project']==sig and a['instance']==k and a['layout']==layout and a['reference']==sha(m/'yuhang_slot.json')
 assert a['program']==sha(R/'fitThrough698.py')and a['body']==sha(R/'body691.py') and a['room']>400000 and a['moving']>100
 assert a['plate']==[[j/2,[]] for j in [*range(177),*range(175,-1,-1)]]
 assert [v[0]for v in a['rotations']]==[0,44,88]and max(v[1]for v in a['rotations'])<.00001
 bad,good=a['paths']
 assert [len(v['placements'])for v in (bad,good)]==[340,436]
 assert 105==bad['hitPoses']==sum(bool(r[3])for r in bad['placements'])
 assert any('小腿'in b and '地板'in c for r in bad['placements']for b,c in r[3])
 assert good['hitPoses']==0 and all(not r[3]for r in good['placements'])
 assert .077<min(r[4][0]for r in good['placements'])<.079
 poses=[row[1:]for row in read(m/'yuhang_slot.json')['poses']]
 assert bad['nodes']==poses and good['nodes']==poses[:2]+[[*v[:2],.128,v[3]]for v in poses[1:]]+[poses[2]]
 for v in (bad,good):
  assert not v['mechanical']
  points=[i[2]for i in v['placements']]
  assert math.dist(points[0],poses[0])<1e-6 and math.dist(points[-1],poses[-1])<1e-6
  assert all(math.dist(u[:3],w[:3])<=.00801 and abs(u[3]-w[3])<=.01301 for u,w in zip(points,points[1:]))
 assert a['rays'][0][2]>1 and abs(a['rays'][-1][2]-.003)<.0001
 return sha(f)
def rise(m,k,sig,layout):
 f=m/(k+'_ascent_first.json');step=read(f)
 assert step['project']==sig and step['layout']==layout and step['instance']==k
 assert step['aperture']==sha(m/(k+'_aperture_first.json'))and step['body']==sha(R/'body691.py')
 assert step['program']==sha(R/'ascend698.py') and step['localTriangles']>=490000
 assert len(step['steps'])==len(step['support'])==7 and step['y']==5.416
 for j,posture in enumerate(step['support']):
  assert len(posture)==2 and len(posture[0]['points'])==24
  for row in posture:
   assert row['core']==18==sum(int(i[4])for i in row['points']if i[0]>=0)
   assert row['full']==sum(int(i[4])for i in row['points'])>=18
   assert all(v[2] and (('柴顶平木' in v[2] or '柴阶木钉' in v[2]) if j else '旧砖' in v[2])for v in row['points']if v[4])
 assert [a['leader']for a in step['runs']]==[-1,1]
 for seq in step['runs']:
  assert not seq['contacts']and len(seq['poses'])==1981 and seq['maxVertexShift']<.013
  for i,phase,x,z,lean,shoes,hits,rate in seq['poses']:
   assert 1<=i<=6 and 0<=phase<6 and not hits and rate<.013
   assert any(math.dist(shoes[s],point)<.000001 for s in ['-1','1']for point in step['steps'][i-1:i+1])
  assert all(math.dist(pair,step['steps'][-1])<1e-6 for pair in seq['poses'][-1][5].values())
 assert len(step['bridge'])==260 and all(not r[-1]for r in step['bridge'])
 first=step['entry'][0]
 assert abs(first[2]+step['origin'][2]-step['steps'][-1][1]-.003)<1e-5 and first[0]==step['steps'][-1][0] and first[1]==step['y']
 assert step['entry'][-1]==read(m/(k+'_aperture_first.json'))['paths'][1]['nodes'][0]
 return sha(f)
def holding(m,k,sig,layout):
 f=m/(k+'_grip_v2.json');grip=read(f)
 assert grip['project']==sig and grip['instance']==k and grip['ascent']==rise(m,k,sig,layout)
 assert grip['body']==sha(R/'body691.py')and grip['program']==sha(R/'handhold698.py')and grip['localTriangles']>270000
 step=read(m/(k+'_ascent_first.json'))
 assert grip['start']==step['entry'][0] and grip['end']==step['entry'][-1]
 assert grip['reach']==len(grip['measures'])==291
 assert len(grip['axes'])==13 and max(z[1]for z in grip['axes'])<.00002
 assert grip['lid']==[[n/2,[]]for n in range(177)]
 assert [a['angle']for a in grip['measures']if a['segment']=='press']==[v[0]for v in grip['lid']]
 assert math.dist(grip['measures'][0]['pose'],grip['start'])<1e-5 and math.dist(grip['measures'][-1]['pose'],grip['end'])<1e-5
 for j,r in enumerate(grip['measures']):
  assert not r['collisions']
  hands=set('左右'if j>=114 else '左'if j>=65 else '')
  assert r['near'].keys()==r['shoulder'].keys()==hands
  for k1,(lo,hi)in r['near'].items():
   assert .0019<lo<=hi<.0023
   length,slack,start,wrist,elbow=r['shoulder'][k1]
   assert abs(length-math.dist(start,wrist))<1e-5 and slack>.055
   assert abs(math.dist(start,elbow)-.308)<1e-5 and abs(math.dist(elbow,wrist)-.269)<1e-5
 if k=='yuhang':
  old=read(m/'yuhang_grip_v1.json')
  assert old['project']==sig and old['ascent']==grip['ascent'] and old['program']==sha(R/'pilotBlind699.py')
  hits=[r['angle']for r in old['measures']if any(t[0]=='右袍袖'for t in r['collisions'])]
  assert len(hits)==51 and min(hits)==63.
  assert all(a['pose']==b['pose']for a,b in zip(old['measures'],grip['measures'],strict=True))
 return sha(f)
ACCESS=('treadPlus','take','touch1','lift1','crest1','above')
def access(m,required=True):
 dst=m/'inspection/access_yuhang';project=sha(m/'yuhang_689.blend')
 if not required and not all((dst/(key+'.json')).exists()for key in ACCESS):return []
 images=[]
 from PIL import Image
 for key in ACCESS:
  j=dst/(key+'.json');photo=dst/(key+'.jpg');row=read(j)
  assert row['key']==key and row['project']==project and row['image']==sha(photo)
  assert row['rig']==sha(R/'handhold698.py')and row['program']==sha(R/('accessView698.py'if key in ('take','above')else 'accessClose698.py'))
  origin=dict(steps='ascent_first',arms='grip_v2',exit='aperture_first')[row['selection'][0]]
  assert row['source']==sha(m/('yuhang_'+origin+'.json'))
  assert row['observation']==dict(collections.Counter(v[0]for v in row['visible']))
  assert len(row['visible'])>0
  parts={'treadPlus':['左靴','右靴'],'above':['左靴','右靴'],'take':['左掌围握']}.get(key,['左掌围握','右掌托板'])
  assert all(row['observation'].get(n,0)>=6 for n in parts)
  with Image.open(photo)as im:
   assert im.size==(1440,810);im.verify()
  images.append(dict(path=photo.as_posix(),sha256=row['image'],label='暗口实测 · '+row['title']))
 assert len(set(im['sha256']for im in images))==len(ACCESS)
 return images
def transfer(m,k,sig,layout):
 f=m/(k+'_tie_v1.json');t=read(f)
 assert t['site']==k and t['project']==sig and t['layout']==layout
 assert t['program']==sha(R/'bridge698.py') and t['localTriangles']>770000
 assert set(t['sources'])=={'actor_store','actor_bed','ascent_first','grip_v2','aperture_first','westrow_v1'}
 assert all(sha(m/(k+'_'+q+'.json'))==value for q,value in t['sources'].items())
 checks=t['traces']
 assert {n:len(v['positions'])for n,v in checks.items()}=={'store_to_tread':158,'opening_to_bed':339,'chest':183}
 for values in checks.values():
  assert not values['collisions'] and values['low'][0]>=8
  for pos,contacts,feet in values['positions']:
   assert not contacts and len(feet)==2 and all(12>=f[0]>=f[1]>=8 and .001<f[2]<=f[3]<.006 for f in feet)
 asc=read(m/(k+'_ascent_first.json'))
 def linked(start,end):
  assert math.dist(start[:3],end[:3])<.00001 and abs(math.remainder(start[3]-end[3],math.tau))<.0001
 def world(t):return [x+y for x,y in zip(asc['origin'],t)]+[t[-1]]
 low=checks['store_to_tread']['positions'];upper=checks['opening_to_bed']['positions']
 linked(low[0][0],read(m/(k+'_actor_store.json'))['trace'][161][2:6])
 linked(low[-1][0],[asc['steps'][0][0]+asc['origin'][0],asc['y']+asc['origin'][1],asc['steps'][0][1]+.003,math.pi])
 linked(upper[0][0],world(read(m/(k+'_aperture_first.json'))['paths'][1]['nodes'][-1]))
 linked(upper[-1][0],read(m/(k+'_actor_bed.json'))['trace'][313][2:6])
 return sha(f)
def furniture(m,k,sig,layout):
 f=m/(k+'_westrow_v1.json');q=read(f)
 assert q['instance']==k and q['project']==sig and q['layout']==layout
 assert q['program']==sha(R/'furnitureCheck699.py') and q['actor']==sha(R/'body691.py')
 assert len(q['leaves'])==4 and len(q['axes'])==32 and all(rec[2]<.00002 for rec in q['axes'])
 assert [a for a,_ in q['motions']]==[i/2 for i in range(157)]
 assert all(len(group)==4 for angle,group in q['motions'])
 for angle,group in q['motions']:
  for leaf in group:
   assert not leaf['clashes']
   assert all('窗枢承托'in b and ('窗销'in a or '铜折页'in a)for a,b in leaf['hinge'])
   assert leaf['bounds'][0][1]>6.43 and leaf['bounds'][0][2]>.945
 # Five 194.6-mm boards with 5.4-mm regular joints. Test both ends, not a loose upper bound.
 box=q['bounds']['panel']['box']
 assert all(math.dist(a,b)<.00001 for a,b in zip(box,[[2.3045,5.2027,-.094],[3.1955,6.1973,0.]],strict=True))
 stamp=read(m/'continuous_grain.json')
 assert stamp['module']==sha(m/'bed_module689.blend')and stamp['source']==sha(R/'improve699.py')
 assert stamp['gap']==.00044 and stamp['channel']=='杉板合纹' and stamp['course']==.1946
 assert collections.Counter(y for _,y in stamp['rows'])=={5.3:2,5.5:2,5.7:2,5.9:2,6.1:2}
 assert abs(box[1][1]-box[0][1]-5*stamp['course']-4*(.2-stamp['course']))<.00001
 assert all(len(r)==51 and min(row[1]for row in r)>.094 for r in q['palm'])
 assert len(q['drawers'])==3 and all(len(r['parts'])==5 for r in q['drawers'])
 for group in q['drawers']:
  assert group['slides']==[[i*.005,[]]for i in range(51)]
 op=m/(k+'_joinery_first.json');r=read(op)
 assert r['project']==sig and r['instance']==k and r['program']==sha(R/'cabinet699.py')
 assert len(r['names'])==3 and all(len(x)==12 for x in r['names'])
 assert len({n for x in r['names'] for n in x})==36
 for tray,faces in zip(r['names'],q['drawers'],strict=True):assert set(faces['parts']).issubset(tray)
 assert r['parts']==[12,12,12]and r['width']==[.374]*3 and r['limits']==[0,.25] and r['environment']>22000
 assert r['sweep']==[[i*.0025,[[],[],[]]]for i in [*range(101),*range(99,-1,-1)]]
 return {'joinery':sha(op),'casements':sha(f),'grain':sha(m/'continuous_grain.json')}

def cabinet(m,required=True):
 dst=m/'inspection/access_yuhang';jpg=dst/'cabinet.jpg';f=dst/'cabinet.json'
 if not required and not f.exists():return []
 from PIL import Image
 data=read(f)
 assert data['program']==sha(R/'cabinet699.py') and data['project']==sha(m/'yuhang_689.blend')
 assert data['source']==sha(m/'yuhang_joinery_first.json')and data['opening']==.233 and data['image']==sha(jpg)
 assert math.dist(data['eye'],[7.386,2.662,5.154])<.00002
 with Image.open(jpg)as im:
  assert im.size==(1440,810);im.verify()
 return [dict(path=jpg.as_posix(),sha256=data['image'],label='柜体实测 · 中屉拉出 23.3 厘米')]
def extra(m,card,required=True):
 if card=='bed':return access(m,required)+cabinet(m,required)
 if card=='store':return access(m,required)
 if card=='inn':return yard(m,required)
 return []
def yard(m,required=True):
 folder=m/'inspection/court_yuhang'
 ordered=['yard','well','apron']
 if not required and not all((folder/(tag+'.json')).is_file()for tag in ordered):return []
 from PIL import Image
 out=[]
 src=m/'yuhang_court_counts.json'
 doc=read(src)
 assert doc['site']=='yuhang' and doc['project']==sha(m/'yuhang_689.blend')and doc['layout']==sha(m/'yuhang_layout.json')
 assert doc['program']==sha(R/'yard699.py')
 assert [o['index']for o in doc['markers']]==list(range(1,10))
 assert [o['item']for o in doc['markers']]==['主楼门石','井心','汲水桶','井后木桶','西侧褐布盆','东侧蓝布盆','院东浅盆','院东木桶','对街院门']
 assert len(set(doc['tubs']))==6
 assert sorted(o['object']for o in doc['markers'][2:8])==doc['tubs']
 for tag in ordered:
  data=read(folder/(tag+'.json'));image=folder/(tag+'.jpg')
  assert data['name']==tag and data['program']==doc['program']and data['source']==sha(src)and data['project']==doc['project']and data['image']==sha(image)
  with Image.open(image)as im:
   assert im.size==((1920,1080)if tag=='yard'else (1440,810));im.verify()
  if tag=='yard':
   assert data['projection']=='ORTHO'and abs(data['span']-29.3)<.001 and math.dist(data['axis'],[0,0,-1])<.0001
   assert all(abs(o['mark'][j]-data['eye'][j])<data['span']*ratio-.35 for o in doc['markers']for j,ratio in enumerate([.5,.28125]))
  out.append(dict(path=image.as_posix(),sha256=data['image'],label='院落实测 · '+data['title']))
 return out
def verify(m,mode='proposed',draft=False):
 lab=root/'.audit/inn698lab'/m.name
 assert mode in ('proposed','active')
 cams=read(lab/(mode+'_cameras.json'))
 assert not cams['faults']and cams['code']==sha(R/'cameraLab698.py')and cams['launcher']==sha(root/'tools/open_environment.py')
 source=renders=0
 deps=read(lab/(mode+'_dependencies.json'));settled=read(m/'portable.json')
 tones=R/(m.name+'_tone_preview.json')if draft else m/'tone_evidence.json'
 tone=read(tones)
 assert tone['program']==sha(R/'tonal698.py') and len(tone['sets'])==13
 assert draft or not tone['pending']
 asset_keys=set()
 selections={'yuhang':read(m/'selection.json'),'yuhang_after':read(m/'variants.json')['yuhang_after']}
 for id,group in tone['sets'].items():
  site,card=id.split('/')
  assert list(group)==['front','reverse','side','wide','plan']
  for (angle,row),photo in zip(group.items(),selections[site][card],strict=True):
   q=row['photo']
   assert Path(q['file'])==R/photo and sha(R/photo)==q['sha256'] and q['sha256']not in asset_keys
   assert min(q['width'],q['height'])>=720 and max(q['width'],q['height'])>=1280
   asset_keys.add(q['sha256']);source+=1
   if 'model'in row:
    view=row['model'];path=Path(view['file']);assert path.is_relative_to(m/'inspection')and path.stem==(angle if card in ('bed','store') else card+'_'+angle)
    assert sha(path)==view['sha256']and min(view['width'],view['height'])>=680
    renders+=1
 assert source==65 and (draft or renders==65)
 mats={};index={};current=[]
 for k in sorted(STATES):
  model=m/(k+'_689.blend');sig=sha(model)
  logs={z:m/(k+'_'+z+'.json')for z in ['layout','materials','camera_clearance','fabric','state','through','light_envelope']}
  signed={z:sha(p)for z,p in logs.items()}
  signed['aperture']=aperture(m,k,sig,signed['layout'])
  signed['ascent']=rise(m,k,sig,signed['layout'])
  signed['grip']=holding(m,k,sig,signed['layout'])
  signed['tie']=transfer(m,k,sig,signed['layout'])
  signed.update(furniture(m,k,sig,signed['layout']))
  counts=m/(k+'_court_counts.json')
  court=read(counts)
  assert court['program']==sha(R/'yard699.py') and court['layout']==signed['layout'] and court['project']==sig and court['site']==k
  assert court['anchorLayout']==sha(m/'yuhang_layout.json')
  assert court['markers']==read(m/'yuhang_court_counts.json')['markers']
  signed['yard']=sha(counts)
  if k=='yuhang':
   for frame in extra(m,'bed',not draft)+yard(m,not draft):
    q=Path(frame['path'])
    signed['passage_'+q.stem]=sha(q.with_suffix('.json'))
   signed['unadjustedRightElbow']=sha(m/'yuhang_grip_v1.json')
  a=read(logs['materials']);b=read(logs['camera_clearance']);u=read(logs['through']);mats[k]=a
  visibility=cams['views'][k];ext=deps[k];portable=settled[k]
  assert sig==visibility['project']==ext['project']==portable['project']==b['project']==a['project']==u['project']
  assert visibility['dependencies']==sha(lab/(mode+'_dependencies.json'))
  assert ext['program']==sha(R/'dependencyLab698.py') and ext['weak']==ext['raw'] and not any(ext[k]for k in ('unpacked','unexplained','missing','linked'))
  assert sorted(i[2]for i in ext['libraries'])==sorted(portable['libraries'])and not any(portable[i]for i in ('errors','external','missing'))
  assert not visibility['missing']and not visibility['external']and visibility['objects']==portable['objects']
  assert len(visibility['views'])==(140 if k=='yuhang'else 40)
  assert len(visibility['actions'])==(8 if k=='yuhang'else 2)
  assert a['script']==sha(R/'surfaceLab698.py')and not a['empty']and a['units']=='METRIC'and a['unitScale']==1
  assert a['summary']['normal']>=330 and a['summary']['pbr']>=340 and len(a['suns'])==1
  assert len(a['lights'])>=100 and all(r['power']>0 for r in a['suns'])
  assert b['program']==sha(R/'travel698.py')and b['layout']==u['layout']==signed['layout'] and b['triangles']>8_000_000
  assert all(sha(m/f)==s for f,s in b['sources'].items())
  assert len(u['measurements'])==21 and not u['contacts']and not u['incomplete']
  assert set(r['name']for r in b['paths']if r['origin']=='through')==u['measurements'].keys()
  assert {r['origin']for r in b['paths']}==CARDS|{'branch','through'}
  assert b['headRadius']==.16 and b['step']==.02
  low=math.inf;count=0
  for path in b['paths']:
   assert path['samples']>=2 and path['maxStep']<=b['step']+.0001
   if path['origin']=='through':assert path['trace']==u['measurements'][path['name']]['trace']
   assert [r['height']for r in path['heights']]==[1.24,1.50,1.74]
   for entry in path['heights']:
    assert entry['clear']and entry['near']and entry['headRadius']==b['headRadius']and 0<=entry['index']<path['samples']
    exact=math.dist(entry['camera'],entry['contact'])
    assert abs(exact-entry['closest'])<.00001
    calc=exact-path['maxStep']*.5-.0001-b['headRadius']
    assert calc>.0 and -.00001<calc-entry['minFree']<.00002
    low=min(low,entry['minFree']);count+=path['samples']
  index[k]=dict(project=sig,receipts=signed,cameraCount=len(visibility['views']),actions=len(visibility['actions']),weakOrigins=sum(ext['weak'].values()),libraryCount=len(ext['libraries']),paths=len(b['paths']),pathStations=count,clearance=low,materials=a['summary'],lights=len(a['lights']),sunAltitude=a['suns'][0]['altitude'])
 x,y=mats['yuhang'],mats['yuhang_after']
 assert x['materials']==y['materials'] and lights(x['lights'])==lights(y['lights'])
 assert all(x[opt]==y[opt]for opt in ['engine','exposure','transform','look','gamma','unitScale'])
 for src in [lab/(mode+'_cameras.json'),lab/(mode+'_dependencies.json')]:
  if not draft:
   out=m/(mode+'_'+src.name.split('_',1)[1])
   if not out.is_file():out.write_bytes(src.read_bytes())
   assert sha(out)==sha(src)
 return dict(mode=mode,draft=draft,photoViews=source,modelViews=renders,project=index,assets=sha(tones),initialCameras=sha(lab/(mode+'_cameras.json')),liveDependencies=sha(lab/(mode+'_dependencies.json')),engine=sha(Path(__file__)))
if __name__=='__main__':
 result=verify(R/sys.argv[1],'active'if '--active'in sys.argv else 'proposed','--draft'in sys.argv)
 print('SIGNED INPUTS',result['photoViews'],result['modelViews'],[(k,v['paths'],v['pathStations'],v['clearance'])for k,v in result['project'].items()],'provisional'if result['draft']else 'complete')

