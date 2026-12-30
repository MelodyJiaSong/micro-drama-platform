from inventory import *
from tools.asset_registry import Registry
from tools.scene_assets import EpisodeAssets
from collections import Counter
cont=art/'_internal/continuity.json'
sr=sh/'series.json';sheet=sh/'local/ep04_s1.json'
files=[regpath,sel,cont,sr,sheet];stamps=list(map(sha,files))
book=read(cont);series=read(sr);s1=read(sheet)
def ref(a):return {k:a[k] for k in ('id','version','sha256')}
def add(a):
 if a['id'] not in assets:
  reg['assets'].append(a);assets[a['id']]=a
 return assets[a['id']]
v3=assets['bg66_shuiyue_environment_v3'];v3.update(variant='environment_v3',status='retired')
v4=Path(v3['path'].replace('environment_v3','environment_v4'))
main=add(dict(v3,id='bg66_shuiyue_environment_v4',variant='environment',status='candidate',version='04',path=v4.as_posix(),sha256=sha(v4),sources=[ref(assets['asset_5c79b8ba1d726a7d']),*v3['sources'][:3]]))
g4=next(g for g in book['groups'] if g['id']=='moon')
card=next(c for c in g4['cards'] if c['id']=='palace')
card['images']=[dict(path=main['path'],label='主供殿 · 写实修订 04 · 待审')]+[dict(path=i['path'],label='原造型参考')for i in card['images'] if i['path']!=main['path']]
card['evidence']='正面写实修订保留青石墙、三尊造像与供案。未定稿，其他机位与历史分镜仅供比对。'
bg=s1['variants'][0]['backgrounds'][0];bg.update(asset=main['id'],image=main['path'],name='环境母图 04 · 待审，未用于出片')
s1.pop('revision')
entry=next(e for e in series['scenes']if e['part']=='ep04' and e['id']=='s1')
entry['revision']=s1['revision']=hashlib.sha256(json.dumps(s1,sort_keys=True).encode()).hexdigest()
for p in reg['packages']:
 for r in assets[p['card']['id']]['sources']:
  slot=assets[r['id']]['slot']
  if slot in ('portrait','views','expressions'):p[slot]=r
 p.update(angles=['正面','侧面','背面'],emotions=['开心','悲伤','愤怒'])
cards={c['id']:(g['id'],c) for g in book['groups'] if g.get('kind')=='background' for c in g['cards']}
extra=dict(id='moreplaces',name='沿途环境补充',kind='background',cards=[])
mapping={'bg6_客栈大堂':'hall','bg9_余杭水岸':'pier','bg5_客栈回廊':'loft','kitchen':'kitchen','road':'inn','fish':'fish','night':'hallway','grave':'tomb','x1.png':'path','x2.png':'forest','x3.png':'landing','x4.png':'bay'}
seen={}
def home(src,name):
 if not src:return 'palace'
 p=src['path'];stem=Path(p).parent.name
 if name=='水月宫前殿':return 'palace'
 if stem=='frames':return mapping[Path(p).name]
 if stem in mapping:return mapping[stem]
 if 'bg90_' in p:return 'drealm'
 for ident,(deck,c) in cards.items():
  if any(p.startswith(z+'/') for z in c.get('origins',[])) or p in [i['path'] for i in c['images']]:return ident
 ident='env-'+src['sha256'][:12]
 c=dict(id=ident,name=name,role='环境母图',summary=name+' · 镜头环境来源',evidence='待补齐多角度和空间资料。',images=[dict(label='环境来源',path=p)],sources=[],related=[],shots=[],plans=[],origins=[str(Path(p).parent.as_posix())])
 extra['cards'].append(c);cards[ident]=(extra['id'],c)
 return ident
paths={a['path']:a for a in assets.values() if a['category']=='背景'}
proof=read(w/'derived_check.json');envs={};counts=Counter()
for key,s in scenes.items():
 for t in s['shots']:
  plate=assets[t['references'][0]['id']];name=plate['title'].split(' · ')[0];assert plate['slot']=='plate'
  src=assets[plate['sources'][0]['id']] if plate['sources'] else None
  ident=home(src,name);deck,c=cards[ident]
  if ident not in envs:
   def image(path):
    if path in paths:return paths[path]
    h=sha(Path(path));paths[path]=add(dict(id='env_'+h[:20],version='1',subject=ident,title=c['name'],kind='image',slot='alternate',category='背景',status='source',sources=[],path=path,sha256=h));return paths[path]
   m=image(c['images'][0]['path'])
   envs[ident]=dict(card=ident,deck=deck,title=c['name'],master=ref(m),status='pending',materials=[],anchors=[],views={},blender=None,simulation='待建',limitations='尚未校准跨机位空间关系。')
   if ident=='palace':
    envs[ident].update(views={'正向':ref(main)},materials=['青灰石墙','暖砂石地','古铜坐像','白石立像'],anchors=['长供案','两只跪垫','三足炉','右侧石座木匣'],limitations='旧工程未按写实修订 04 校准，反打和侧向视图待核对。')
  env=envs[ident];master=env['master'];method='待核对';framing=None
  if src:
   r=proof[plate['id']];assert r['match'] and r['plate']==plate['sha256'] and r['sha256']==src['sha256']
   method='裁切';framing=r['plane']
  t['environment']=dict(home=ident,plate=ref(plate),master=master,method=method,source=ref(src) if src else None,framing=framing)
  counts['missing' if not src else 'same' if src['sha256']==master['sha256'] else 'different']+=1
if extra['cards']:book['groups'].append(extra)
reg.update(schemaVersion='drama-assets/v2',environments=envs);doc.update(assetStandard='drama-assets/v2')
print(len(envs),len(extra['cards']),counts)
Registry.model_validate(reg);EpisodeAssets.model_validate(doc)
assert list(map(sha,files))==stamps
if 'write' in sys.argv:
 for f in files:
  b=w/'before_env_schema'/f.name
  if not b.exists():save(b,read(f))
 save(sheet,s1);doc['scenes']['ep04_s1']['sha256']=sha(sheet)
 for f,v in zip(files,[reg,doc,book,series]):save(f,v)



