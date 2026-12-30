from pathlib import Path
import hashlib,json,sys,copy
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools import asset_registry as ar,scene_assets as sa
owner=Path('ai_videos/xianjian_retake')
ref=owner/'_internal/asset_registry.json'
ep=owner/'episodes/ep01'
shots=ep/'_internal/scene_assets.json'
w=Path(__file__).resolve().parent
D=owner/'2_世界观人设/_internal/stages/island/pond112'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
prior={p:p.read_bytes() for p in (ref,shots)}
reg,doc=map(json.loads,prior.values())
table={x['id']:x for x in reg['assets']}
B=reg['buildings']['island'];old=B['blender']
assert old['sha256'].startswith('91ee645ae610') and B['layout']['sha256'].startswith('6b77b121354d')
def add(source,path,refs):
 x=copy.deepcopy(table[source['id']]);assert x['sha256']==source['sha256'] and sha(x['path'])==x['sha256']
 x.update(id='spring112_'+x['id'].removeprefix('space03_'),version='112',path=path.as_posix(),sha256=sha(path),sources=refs)
 assert x['id'] not in table
 if x['kind']=='geometry':x['title']='仙灵岛林岸 · 桃林双池与搭衣石'
 if x['subject']=='willow':
  assert Image.open(path).size==(1920,1080);Image.open(path).verify()
 reg['assets'].append(x);table[x['id']]=x
 return {k:x[k] for k in ('id','version','sha256')}
new=add(old,D/'island.blend',[*table[old['id']]['sources'],old])
layout=add(B['layout'],D/'map.json',[new])
B.update(blender=new,layout=layout)
mp=read(D/'map.json')
for card in B['cameras']:
 env=reg['environments'][card]
 if env['instance']!='island':env=env['variants']['island']
 assert env['blender']==old and env['status']=='pending' and not env.get('inspection')
 env.update(blender=new,layout=layout)
 for label,link in env['views'].items():
  prev=Path(table[link['id']]['path'])
  if card=='willow':env['views'][label]=add(link,D/prev.name,[env['master'],new,layout])
  else:
   assert mp[card]==read(D.parent/'map.json')[card]
   env['views'][label]=add(link,prev,[env['master'],new,layout,link])
 if card=='willow':
  env.update(anchors=list(mp[card]['anchors']),materials=mp[card]['materials'],limitations='据本机《仙剑98》场景17、M119及桥口折返实走重建。衣物在矮石上，老树桩在其右后方。岛岸米制尺寸、树高与光照为美术推定，待独立验收。')
changed=[]
for k,s in doc['scenes'].items():
 for stage in [s.get('stage'),*s.get('cuts',{}).values()]:
  if stage and stage.get('instance')=='island':
   assert stage['blender']==old
   stage['blender']=new
   changed.append(k)
ar.Registry.model_validate(reg)
sa.EpisodeAssets.model_validate(doc)
print('updated',len(changed),sorted(set(changed)))
def encode(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def put(p,buf):
 f=p.with_suffix('.spring112.tmp');f.write_bytes(buf);f.replace(p)
if '--publish' in sys.argv:
 dst=w/'before';dst.mkdir(exist_ok=True);(dst/'.gitignore').write_text('*\n')
 for p,buf in prior.items():
  assert p.read_bytes()==buf
  if not (dst/p.name).exists():(dst/p.name).write_bytes(buf)
 written={}
 try:
  for p,x in zip(prior,[reg,doc]):
   assert p.read_bytes()==prior[p];written[p]=encode(x);put(p,written[p])
  ar.registry(owner.resolve());sa.load(ep.resolve())
 except:
  for p,buf in written.items():
   if p.read_bytes()==buf:put(p,prior[p])
  raise

