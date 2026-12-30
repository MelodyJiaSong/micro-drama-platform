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
d.update(video=copy(d['video']),tagline='水月宫前殿 · 走位预演 10 · 彩色站位 12')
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
 add(z/f'person{n}.png','几何人物图 · 同色对应，服色以角色参考为准','layout')
 shot['inputViews']=dict(zip(('plate','camera','figures'),[r['sha256'] for r in refs]))
 prefix='写实古装武侠电影。@图片1 取水月宫前殿的旧木柱、斑驳灰墙与窗光，保留真实材质。@图片2 只指示空间关系，浅蓝扇区为机位视野，黑尖角为人物朝向。绿门在下方，棕色双环为柱，金色六边形为铜炉，砖红长条为供案。@图片3 只限定画内人物的大小、遮挡、朝向与裁切。两图同色对应，俯视图中蓝圆为李逍遥，橙色菱形为赵灵儿，紫方块为姥姥。人物色码仅用于识别，服色以角色参考为准，不渲染图例和文字。画外人物不入镜，不画图示、色块、几何人或摄影机。'
 if n==1:prefix+='紫色空框是姥姥的起点，虚线为走位，按图中落位收镜。'
 for r in g['inputs'][1:]:
  tag=add(Path(r['path']),r['role'],r.get('purpose'),r['kind'])
  prefix+=tag+' 只取'+r['role'].split(' · ')[0]+('的声线，忽略样句。' if r['kind']=='audio' else '的面容、发型和衣着，三视图为同一人。')
 p=folder/'prompt.txt';p.write_bytes(('\n'.join([prefix,shot['text'],g['suffix']])).encode())
 g.update(inputs=refs,prefix=prefix,promptPath=p.as_posix(),promptSha256=sha(p))
q=z.parent/'preview.json';u=VisualUsage(Path.cwd(),q,d)
for g,r in u.uploads:
 if r['kind']=='image':u.files[r['path']].update(referenceUse='generation-reference',purpose=r['purpose'])
plan['visualUsage']=u.files;save(q,d);print(len(u.uploads))
