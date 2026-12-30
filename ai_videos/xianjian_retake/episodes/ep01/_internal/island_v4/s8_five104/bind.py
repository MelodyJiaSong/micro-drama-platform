from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_five104';old=d/'previews/local_ep03_s8'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
q.mkdir(exist_ok=True)
z=read(old/'audio_preview.json')
assert sha(old/'audio_preview.json')=='b691ee82e95d77754c9e0dae6e00af6ff83ab65f5670078cdb04623fae35fc26'
from tools import scene_assets,asset_registry,seedance_audit
from tools.visual_usage import VisualUsage
dr=d.parents[1];internal=d/'_internal';sh=internal/'scene_shots';key='ep03_s8'
paths=[dr/asset_registry.CATALOG,internal/'reference_use.json',internal/'scene_assets.json',sh/'local/ep03_s8.json',sh/'numbering.json',sh/'index.json',sh/'series.json',internal/'scene_reviews/ep03_s8/shot_inputs.json']
prior={f:f.read_bytes() for f in paths}
reg,policy,doc,sheet,nums,idx,series,binding=[json.loads(prior[f]) for f in paths]
assert binding['sha256']==sha(old/'audio_preview.json')
data=read(q/'audio_preview.json');plan=data['seedance'];groups=plan['groups'];rows=read(w/'layouts/ep03_s8/projection.json')
new=read(w/'newrefs.json')
def link(x):return {k:x[k] for k in ('id','version','sha256')}
def source(id,f,kind,slot,title,parents=[]):
 return dict(id=id,version='1',sha256=sha(f),subject='willow104',category='背景' if kind=='image' else '镜头',title=title,kind=kind,slot=slot,status='source',path=f.as_posix(),sources=list(map(link,parents)))
geo=source('willow104_geo',w.parent/'cave141/Orchard.blend','geometry','geometry','桃林水岸 · 粗模')
new.append(geo)
reg['assets']+=new
lookup={x['id']:x for x in reg['assets']}
env=reg['environments']['willow']
assert env['status']=='pending' and not env['views']
for role,id in [('正向','asset_6e7665ae811119e0'),('广角空间总览','asset_a0a208e852787c9d')]:
 entry=lookup[id];entry['status']='source';env['views'][role]=link(entry)
lookup[env['master']['id']]['status']='source'
for role,label in [('反向','reverse'),('侧向','side'),('俯视布局','top')]:
 e=source('willow104_'+label,w/(label+'.png'),'image','alternate','水畔树桩 · '+role+' · 粗模',[geo]);reg['assets'].append(e);env['views'][role]=link(e)
 assert e['sha256'] not in policy['allowed']
 policy['review'][e['sha256']]=e['path']
env.update(blender=link(geo),materials=['潮湿石板与苔痕','深褐树皮与外露根系','浅粉桃花与青绿湖面'],anchors=['湖边老树桩','贴岸石径','岸上桃树','远处石桥'],simulation='粗模',limitations='反向、侧向、顶视来自 Orchard 走位粗模，仅作空间核对。蓝衫与簪是后场陈设，当前五镜不入画。材质及植被按正向净景和母图，未做实景测量。',status='current')
asset_registry.Registry.model_validate(reg)
scene=doc['scenes'][key];assert scene['sha256']==sha(paths[3]) and len(scene['shots'])==4
edition=copy.deepcopy(sheet['variants'][0]);edition.update(id='five104',title='桃林里 · 试路五镜',reviewed=False,adopted=[],checks=['刻字面须正对来人，竖排仙灵洞天四字清晰','手掌受阻后先回收，再听见水声','不露蓝衫、白花簪或水声来源'])
edition['shots'].insert(2,dict(id='st3',title='伸手试路',used=[],other=[],clips=[],subtitle='',sourceShot='st3'))
edition['backgrounds'][0]['shots']=[x['id'] for x in rows];scene['shots'].insert(2,copy.deepcopy(scene['shots'][2]))
for r,pick,g,it,bs in zip(rows,scene['shots'],groups,data['items'],edition['shots'],strict=True):
 st=r['id'];bs.update(id=st,title=it['title'],detail=it['detail'],draft=Path(g['promptPath']).read_text('utf8'))
 for c in bs.get('clips',[])+([bs['board']] if bs.get('board') else []):c['shot']=r['key']
 refs={f['slot']:link(lookup[f['asset']]) for f in g['inputs'] if f['slot'] in ['overhead','blocking','plate']}
 pick.update(id=st,title=it['title'],references=list(refs.values()))
 pick['environment'].update(plate=refs['plate'],source=env['views']['正向'],framing=r['plane'])
 for slot in ['plate','blocking','overhead']:
  ref=refs[slot];assert ref['sha256'] not in policy['review']
  policy['allowed'][ref['sha256']]=['plate' if slot=='plate' else 'layout']
for path,info in plan['visualUsage'].items():
 if info['referenceUse']=='preview-only':
  assert info['sha256'] not in policy['allowed'];policy['review'][info['sha256']]=path
sheet['variants'].insert(0,edition);sheet.pop('revision');sheet['revision']=hashlib.sha256(json.dumps(sheet,sort_keys=True).encode()).hexdigest()
for x in series['scenes']:
 if x['part']=='ep03' and x['id']=='s8':x.update(revision=sheet['revision'],count=5)
for o in [idx,nums]:
 a=o['aliases']['s38'];a['shots']={x['id']:x['id'] for x in rows};a['variants']['five104']=a['shots']
binding.update(source=(q/'audio_preview.json').as_posix(),sha256=sha(q/'audio_preview.json'))
def encode(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
scene['sha256']=hashlib.sha256(encode(sheet)).hexdigest()
scene_assets.EpisodeAssets.model_validate(doc)
out=[reg,policy,doc,sheet,nums,idx,series,binding]
bak=w/'before';bak.mkdir(exist_ok=True)
def put(f,buf):
 tmp=f.with_suffix('.five104.tmp');tmp.write_bytes(buf);tmp.replace(f)
for f in paths:
 assert f.read_bytes()==prior[f];(bak/(f.name+'.bak')).write_bytes(prior[f])
changed={}
try:
 for f,obj in zip(paths,out):
  assert f.read_bytes()==prior[f];changed[f]=encode(obj);put(f,changed[f])
 result=seedance_audit.audit_scene(Path.cwd(),d.resolve(),key)
 print(result['validation'])
 assert all(x['status']=='passed' for x in result['validation'])
except:
 for f,buf in changed.items():
  if f.read_bytes()==buf:put(f,prior[f])
 raise

