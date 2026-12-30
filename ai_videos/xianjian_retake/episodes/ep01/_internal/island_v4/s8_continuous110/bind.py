from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_continuous110';old=d/'previews/local_ep03_s8_five104c'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
p=d/'previews/ep03_s8_board108';b=read(p/'preview.json');z=read(old/'audio_preview.json');reg=read(d.parents[1]/'_internal/asset_registry.json');db={x['id']:x for x in reg['assets']}
from tools import scene_assets,asset_registry,seedance_audit
from tools.visual_usage import VisualUsage
dr=d.parents[1];internal=d/'_internal';sh=internal/'scene_shots';key='ep03_s8'
paths=[dr/asset_registry.CATALOG,internal/'reference_use.json',internal/'scene_assets.json',sh/'local/ep03_s8.json',sh/'numbering.json',sh/'index.json',sh/'series.json',internal/'scene_reviews/ep03_s8/shot_inputs.json']
prior={f:f.read_bytes() for f in paths}
reg,policy,doc,sheet,nums,idx,series,binding=[json.loads(prior[f]) for f in paths]
assert binding['sha256'].startswith('a6c8e6d49c10')
data=read(q/'preview.json');plan=data['seedance'];groups=plan['groups'];rows=read(w/'layouts/ep03_s8/projection.json')
new=read(w/'newrefs.json')
def link(x):return {k:x[k] for k in ('id','version','sha256')}
def source(id,f,kind,slot,title,parents=[]):
 return dict(id=id,version='1',sha256=sha(f),subject='willow104',category='背景' if kind=='image' else '镜头',title=title,kind=kind,slot=slot,status='source',path=f.as_posix(),sources=list(map(link,parents)))
lookup={x['id']:x for x in reg['assets']}
for entry in new:
 assert entry['id'] not in lookup
 reg['assets'].append(entry);lookup[entry['id']]=entry
stone=reg['environments']['stonepair']
front=lookup['asset_0d3a4dca6daf44f6'];assert front['status'] in ('candidate','source') and sha(front['path'])==front['sha256']
front['status']='source';stone['views'].setdefault('正向',link(front))
asset_registry.Registry.model_validate(reg)
scene=doc['scenes'][key];assert scene['sha256']==sha(paths[3]) and len(scene['shots'])==5
edition=dict(id='continuous110',title='桃林里 · 三个连续镜头',reviewed=False,adopted=[],checks=['读碑、摘果、采草连续完成','在双像桥口受阻，退回近岸','水边由蓝衫移至木瓢，无人物入画'],shots=[],backgrounds=[])
scene['shots']=scene['shots'][:3]
for r,pick,g,it in zip(rows,scene['shots'],groups,data['items'],strict=True):
 st=r['id'];edition['shots'].append(dict(id=st,title=it['title'],detail=it['detail'],draft=Path(g['promptPath']).read_text('utf8'),used=[],other=[],clips=[],subtitle=r['subtitle'],sourceShot=st))
 edition['backgrounds'].append(dict(image=g['inputs'][0]['path'],name=r['place'],shots=[st]))
 home='stonepair' if st=='st2' else 'willow';env=reg['environments'][home]
 pick.update(characterPackages=g['shots'][0]['characterPackages'],speakers=r['speakers'])
 pick['environment'].update(home=home,master=env['master'])
 refs={f['slot']:link(lookup[f['asset']]) for f in g['inputs'] if f['slot'] in ['overhead','blocking','plate']}
 pick.update(id=st,title=it['title'],references=list(refs.values()))
 pick['environment'].update(plate=refs['plate'],source=env['views']['正向'],framing=r['plane'])
 for slot in ['plate','blocking','overhead']:
  ref=refs[slot];assert ref['sha256'] not in policy['review']
  policy['allowed'][ref['sha256']]=['plate' if slot=='plate' else 'layout']
for path,info in plan['visualUsage'].items():
 if info['referenceUse']=='preview-only':
  assert info['sha256'] not in policy['allowed'];policy['review'][info['sha256']]=path
policy['review'][data['sha256']]=data['video']
sheet['variants'].insert(0,edition);sheet.pop('revision');sheet['revision']=hashlib.sha256(json.dumps(sheet,sort_keys=True).encode()).hexdigest()
binding.update(source=(q/'preview.json').as_posix(),sha256=sha(q/'preview.json'),requireStoryboard=True)
for x in series['scenes']:
 if x['part']=='ep03' and x['id']=='s8':x.update(revision=sheet['revision'],count=3,storyboardReview=dict(folder=q.name,sha256=data['sha256'],inputVersion=binding['sha256'],links={}))
for o in [idx,nums]:
 a=o['aliases']['s38'];a['shots']={x['id']:x['id'] for x in rows};a['variants']['continuous110']=a['shots']
def encode(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
scene['sha256']=hashlib.sha256(encode(sheet)).hexdigest()
scene_assets.EpisodeAssets.model_validate(doc)
out=[reg,policy,doc,sheet,nums,idx,series,binding]
bak=w/'before';bak.mkdir(exist_ok=True);(bak/'.gitignore').write_text('*\n')
def put(f,buf):
 tmp=f.with_suffix('.continuous110.tmp');tmp.write_bytes(buf);tmp.replace(f)
for f in paths:
 assert f.read_bytes()==prior[f];(bak/(f.name+'.bak')).write_bytes(prior[f])
changed={}
try:
 for f,obj in zip(paths,out):
  assert f.read_bytes()==prior[f];changed[f]=encode(obj);put(f,changed[f])
 result=seedance_audit.audit_scene(Path.cwd(),d.resolve(),key)
 print(result['validation'])
 assert all(x['status']=='passed' for x in result['validation'][:5])
except:
 for f,buf in changed.items():
  if f.read_bytes()==buf:put(f,prior[f])
 raise

