from pathlib import Path
import sys,hashlib,json,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
z=Path(__file__).resolve().relative_to(Path.cwd()).parent
b=z.parents[1]/'ep04_s44_block10/_internal'
def read(p):return json.loads(p.read_bytes())
def save(p,d):p.write_bytes((json.dumps(d,indent=2,ensure_ascii=False)+'\n').encode())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(src):
 p=z/Path(src).name;shutil.copyfile(src,p);return p.as_posix()
d=read(b.parent/'preview.json');plan=d['seedance'];plan.pop('visualUsage',None)
d.update(video=copy(d['video']),tagline='水月宫前殿 · 走位预演 10 · 定妆原照 16')
app={}
for n,item in enumerate(d['items'],1):
 item['image']=copy(item['image'])
 p=z/'art'/('master.png' if n==1 else f'plate{n}.png')
 app[item['key']]=dict(tag='@图片1',path=p.as_posix(),sha256=sha(p))
save(z/'appearance.json',app)
cal=read(b/'calibration.json');cal['appearanceSha256']=sha(z/'appearance.json');save(z/'calibration.json',cal)
for n,g in enumerate(plan['groups'],1):
 folder=z/g['id'];up=folder/'upload';up.mkdir(exist_ok=True,parents=True)
 s=g['space'];s.update(calibration=(z/'calibration.json').as_posix(),calibrationSha256=sha(z/'calibration.json'))
 for ref in s['localReferences']:ref['path']=copy(ref['path'])
 shot=g['shots'][0]
 def ref(p,kind,role,tag):
  return dict(path=p.as_posix(),name=p.name,bytes=p.stat().st_size,sha256=sha(p),kind=kind,role=role,tag=tag)
 shot['overhead']=dict(**ref(z/f'audit{n}.png','image','带标注的本地俯视图','俯视核对'),referenceUse='preview-only')
 refs=[]
 from tools.asset_registry import registry
 reg=registry(z.parents[4])
 table={a.id:a for a in reg.assets};packages={p.id:p for p in reg.packages}
 key=shot['staging']['key']
 picks=shot['characterPackages']=read(z/'casting.json')[key]
 def add(asset,role,purpose):
  a=table[asset];p=Path(a.path)
  r=ref(p,a.kind,role,f'@图片{len(refs)+1}' if a.kind=='image' else '@音频1')
  r.update(asset=a.id,assetVersion=a.version,purpose=purpose,referenceUse='generation-reference')
  refs.append(r)
 for slot,role in [('plate','场景外观 · 水月宫前殿实景质感'),('overhead','机位俯视图 · 蓝圆李逍遥、橙菱形赵灵儿、紫方块姥姥'),('blocking','带景走位图 · 同色人物、物件位置与遮挡')]:
  add('ep1_'+key+'_'+slot,role,'plate' if slot=='plate' else 'layout')
 shot['inputViews']=dict(zip(('plate','camera','figures'),[r['sha256'] for r in refs]))
 faces={
  '李逍遥':('xiaoyao',{1:'闻声一惊',3:'想解释又忍住',7:'诚恳请求',8:'紧张戒备'}),
  '赵灵儿':('linger',{1:'惊讶回头',3:'急切维护',5:'柔声求情',8:'担心逍遥'}),
  '姥姥':('laolao',{1:'警惕拦路',2:'愤怒喝止',4:'严肃追问',6:'由怒转为担忧',8:'警惕审视'})}
 for who,k in picks.items():
  add(packages[k].card.id,who+' · '+packages[k].version+' 定妆、三视图及三表情','identity')
 speaker=d['items'][n-1]['subtitle'].split('：')[0]
 if speaker in picks:add(packages[picks[speaker]].voice.id,speaker+' · 音色','voice')
 from directions import build,VERSION
 plan['schemaVersion']=VERSION
 build(n,shot,g,refs,faces,d['items'][n-1])
 prefix=g['prefix']
 assert len([r for r in refs if r['kind']=='image'])<=9
 p=folder/'prompt.txt';p.write_bytes(('\n'.join([prefix,shot['text'],g['suffix']])).encode())
 g.update(inputs=refs,prefix=prefix,promptPath=p.as_posix(),promptSha256=sha(p))
q=z.parent/'preview.json';u=VisualUsage(Path.cwd(),q,d)
for g,r in u.uploads:
 if r['kind']=='image':u.files[r['path']].update(referenceUse='generation-reference',purpose=r['purpose'])
plan['visualUsage']=u.files;save(q,d);print(len(u.uploads))


