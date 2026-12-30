"""勘景图与定装图分别核验。勘景图走环境库现有实机/勘景素材区，禁止充当正式五向图。"""
from pathlib import Path
import json,math,hashlib,collections
from PIL import Image
read=lambda f:json.loads(f.read_bytes())
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def pic_for(m,k,c,p):
 if c in ('bed','store'):
  folder=k+('_store' if c=='store'else '')
  name=p
 else:
  folder=('plans_'if p=='plan'else 'house_')+k
  name=c+'_'+p
 return m/'inspection'/folder/(name+'.jpg')
def canonical(img,title,digest):
 path=img.resolve().relative_to(Path.cwd().resolve())
 assert path.parts[:2]==('ai_videos','xianjian_retake')and sha(img)==digest
 with Image.open(img)as im:
  if img.suffix=='.jpg':assert im.width>=1440 and im.height>=644
  im.verify()
 return dict(label=title,path=path.as_posix(),sha256=digest)
def game(root,seq,title):
 f=root/(seq+'.png');meta=read(f.parent/'walk.json')[int(f.stem)]
 assert meta['frame']==f.name
 return canonical(f,title+f" · 场景 {meta['map']} · ({meta['u']:g}, {meta['v']:g})",meta['sha256'])
def verify_frames(m,k,c,h,required=True):
 r=m.parent
 views=read(m/(k+'_'+('' if c=='bed'else c)+'views.json'))
 labels={'front':'正向','reverse':'反向','side':'侧向','wide':'广角','plan':'俯视剖切'}
 extras={'inn':('wash','井边近景'),'hall':('diagonal','斜向全堂'),'loft':('cut','楼上看席面'),'sickbed':('exit','卧房出门'),'bed':('desk','书案'),'store':('foot','杆底')}
 if c=='inn'and 'survey_oldside'in views:labels['survey_oldside']='侧向对照 · 井西向东'
 if c in extras and extras[c][0]in views:
  angle,label=extras[c];labels[angle]=label
 if m.name in ('m51','m52','m53'):
  additional={'hall':{'counter':'账台与陶架','service':'柜台工作位'},'kitchen':{'shelves':'碗柜与食材','fire':'灶口与柴'},'west':{'scrolls':'西厢画轴','desk':'西厢壶盏'},'middle':{'scrolls':'中厢画轴','desk':'中厢壶盏'},'store':{'steps':'柴垛踏面'},'sickbed':{'bedside':'榻侧与灯盏'},'loft':{'landing':'楼梯与上层落点'}}
  labels.update(additional.get(c,{}))
 output=[]
 for p,label in labels.items():
  f=pic_for(m,k,c,p)
  meta=f.with_suffix('.receipt.json')
  if not required and not meta.exists():continue
  receipt=read(meta);view=views[p]
  assert receipt['project']==h and receipt['view']==view and view['camera']==receipt['camera']
  assert math.dist(receipt['eye'],view['eye'])<.002 and receipt['samples']>=24
  if m.name in ('m51','m52','m53'):
   assert receipt['program']==sha(r/'still741.py') and receipt['device']=='GPU'
   log=read(m/(k+'_correction.json'))
   key=log['operations']['meter741']['ev']
   assert abs(receipt['exposure']-key[view['camera']])<.001
   assert (receipt['projection']=='PANO')==(view['camera'] in log['cylindrical'])
  else:assert receipt['program']==sha(r/'still729.py')
  output.append(canonical(f,'同版工程 · '+label,receipt['image']))
 if required:assert len(output)==len(labels)
 return output
def cases(m,k,c,field,required=True):
 r=m.parent
 h=field['hash']
 ref=read(m/(k+'_daylight.json'))
 assert h==ref['project']and ref['desk']==sha(m/(k+'_layout.json'))
 if m.name=='m46':assert ref['program']==sha(r/'corner729.py')
 elif m.name in ('m51','m52','m53'):
  from lineage741 import inspect
  assert inspect(m,k)==ref
 elif m.name in ('m47','m48'):
  assert ref['program']==sha(r/'finishCourtyard729.py') and all(d==sha(r/name) for name,d in ref['programs'].items())
  assert ref['original']==sha(r/'m46'/(k+'_689.blend'))
 else:
  prev=read(r/'m48'/(k+'_daylight.json'))
  art=read(m/(k+'_finish.json'))
  assert ref['program']==sha(r/('inside729.py' if m.name=='m49'else 'insideFinal729.py')) and all(d==sha(r/name) for name,d in ref['programs'].items())
  assert ref['original']==prev['project']==sha(r/'m48'/(k+'_689.blend'))==art['source']
  assert prev['program']==sha(r/'finishCourtyard729.py') and all(d==sha(r/name) for name,d in prev['programs'].items())
  assert prev['original']==sha(r/'m46'/(k+'_689.blend'))
  assert art['originalGeometry']==prev['geometry'] and ref['finish']==sha(m/(k+'_finish.json'))
  assert ref['packs']==prev['packs'] and prev['desk']==ref['desk'] and len(art['assignment'])==sum(art['rooms'].values())
 rows=field['files']
 if c=='inn':
  assert k=='yuhang'
  proof=r/'729/east';meta=read(proof/'source.json')
  assert sha(proof/'source.json')==ref['originalWalk']
  for seq,title in [('south102/06','实机 · 出篱南行'),('south102/10','实机 · 南端回看'),('east/06','实机 · 穿过东口'),('east/10','实机 · 东街')]:
   f=proof/'game'/seq.split('/')[0]/'walk.json'
   assert sha(f)==meta['walks'][f.parent.name.removeprefix('south')]
   rows.append(game(proof/'game',seq,title))
  for item in ['both','south','east','north']:
   im=m/'inspection/streets_yuhang'/(item+'.jpg')
   rec=im.with_suffix('.json')
   if not required and not rec.exists():continue
   raw=read(rec)
   assert raw['project']==h and raw['program']==sha(r/('streets741.py'if m.name in ('m51','m52','m53')else'streets729.py'))and raw['source']==sha(m/(k+'_daylight.json'))
   rows.append(canonical(im,raw['label'],raw['image']))
 if c=='annex':rows.append(game(r/'game','hallLeft/03','实机邻区 · 大堂'))
 if c=='lower':rows.append(game(r/'game','backKitchen/03','实机邻区 · 厨廊'))
 if c in ('lower','annex'):field['note']+=' 实机图仅标明相邻区域。该房间为影片补景。'
 if k=='yuhang_after':field['note']+=' 实机图核对地点与朝向。倒凳、翻杯、茶渍是剧情变景，详见本实例的定装与同版工程勘景。'
 if c=='hall'and m.name in ('m51','m52','m53'):
  field['note']+=' 大堂正反向用中心柱面宽景保留柜台与三席的关系。机内视框以 Cycles 渲染为准，斜向、侧向、柜台使用普通透视。'
 field['note']+=' 同版工程图为勘景，俯视图采用剖切。'
 rows.extend(verify_frames(m,k,c,h,required))
 names=collections.Counter()
 for row in rows:
  n=row['label'];names[n]+=1
  if names[n]>1:row['label']+=' · 第'+str(names[n])+'帧'
  assert sha(Path(row['path']))==row['sha256']
  assert Path(row['path']).is_relative_to(Path('ai_videos/xianjian_retake/2_世界观人设/_internal/bed689'))
  assert not ('/inspection/'in row['path']and '/'+m.name+'/'not in row['path'])
 assert len({q['label']for q in rows})==len(rows)
 if required:assert len(rows)>=6
def routes(m,a,b,sha):
 names={'门石向东南穿篱到横街':[6.41,-39.471],'门石向东穿街口':[18.348,-16.03]}
 assert len(a['paths'])==len(b['paths'])==71 and a['headRadius']==b['headRadius']==.16
 for doc in [a,b]:
  k=doc['instance'];file=m/(k+'_actor_inn.json');data=read(file)
  assert data['project']==doc['project']and doc['sources'][file.name]==sha(file)
  assert data['routes729']==sha(m.parent/('pathsFine729.py' if m.name=='m46'else 'pathsAll729.py'))
  assert not data['intersections']and not data['ground']
  assert all(len(q['heights'])==3 and all(t['clear'] and t['minFree']>0 for t in q['heights']) for q in doc['paths'])
  for n,end in names.items():
   row,=[q for q in doc['paths']if q['name']==n and q['origin']=='inn']
   assert math.dist(row['end'][:2],end)<.001 and row['start'][:2]==[3.4,-13.65]
   assert row['samples']>700 and row['maxStep']<.0201
  changes=read(m/(k+'_daylight.json'))['changes']
  assert changes['setback']['metres']==5.68 and len(changes['setback']['objects'])==69
  for target,q in zip([changes['south'],changes['east']],names):
   assert any(p[0]==q and math.dist(target[:2],p[2:4])<.001 for p in data['trace'])
 assert [(q['origin'],q['name'])for q in a['paths']]==[(q['origin'],q['name'])for q in b['paths']]

