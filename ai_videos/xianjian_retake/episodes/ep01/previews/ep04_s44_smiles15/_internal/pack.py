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
d.update(video=copy(d['video']),tagline='水月宫前殿 · 走位预演 10 · 定妆核对 15')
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
 def add(src,role,purpose=None,kind='image'):
  p=up/(f'{len(refs)+1:02}_'+src.name);shutil.copyfile(src,p)
  r=ref(p,kind,role,f'@图片{len(refs)+1}' if kind=='image' else '@音频1')
  if purpose:r.update(purpose=purpose,referenceUse='generation-reference')
  refs.append(r);return r['tag']
 add(Path(app[d['items'][n-1]['key']]['path']),'场景外观 · 水月宫前殿实景质感','plate')
 add(z/f'camera{n}.png','机位俯视图 · 蓝圆李逍遥、橙菱形赵灵儿、紫方块姥姥','layout')
 add(z/f'stage{n}.png','带景走位图 · 同色人物、物件位置与遮挡','layout')
 shot['inputViews']=dict(zip(('plate','camera','figures'),[r['sha256'] for r in refs]))
 faces={
  '李逍遥':('xiaoyao',{1:'闻声一惊',3:'想解释又忍住',7:'诚恳请求',8:'紧张戒备'}),
  '赵灵儿':('linger',{1:'惊讶回头',3:'急切维护',5:'柔声求情',8:'担心逍遥'}),
  '姥姥':('laolao',{1:'警惕拦路',2:'愤怒喝止',4:'严肃追问',6:'由怒转为担忧',8:'警惕审视'})}
 for r in g['inputs'][1:]:
  who=r['role'].split(' · ')[0]
  if r['kind']=='audio':
   if n in (3,5):
    portrait=z.parents[4]/'2_世界观人设/characters/c34_赵灵儿/赵灵儿人物卡_LY45/LY45.png'
    assert sha(portrait)=='df5a005ff6b0332686612c329ca83c430a447744918371f7b78a9b028c8f0ecd'
    add(portrait,'赵灵儿 · LY45 定妆原照，正面与双侧面','identity')
   tag=add(Path(r['path']),r['role'],None,'audio')
   continue
  stem,acting=faces[who]
  source=z/'cast/linger_views.png' if who=='赵灵儿' else Path(r['path'])
  tag=add(source,who+' · 全身三视图','identity')
  em=add(z/'cast'/('LY45_faces.png' if who=='赵灵儿' else stem+'_faces.png'),who+(' · LY45 派生' if who=='赵灵儿' else '')+' · 开心 / 悲伤 / 愤怒','identity')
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


