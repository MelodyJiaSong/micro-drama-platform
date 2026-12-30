from pathlib import Path
import sys,collections,json,hashlib,subprocess,concurrent.futures
root=Path.cwd()
sys.path.insert(0,str(root))
w=Path(__file__).resolve().parent.relative_to(root)
ep=w.parents[1];d=ep.parents[1];art=d/'2_世界观人设';lib=art/'_internal/asset_library'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,o):
 p.parent.mkdir(parents=True,exist_ok=True)
 t=p.with_suffix('.completion-tmp');t.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n','utf8');t.replace(p)
regpath=d/'_internal/asset_registry.json';reg=read(regpath);assets={a['id']:a for a in reg['assets']};packs={a['id']:a for a in reg['packages']}
sel=ep/'_internal/scene_assets.json';doc=read(sel);scenes=doc['scenes']
usage=collections.Counter(n for sc in scenes.values() for a in sc['shots'] for n in a['characterPackages'].values())
def linkpath(p,k):
 a=assets[p[k]['id']];source=Path(a['path'])
 assert sha(source)==a['sha256']==p[k]['sha256']
 return source
def generate(dest,prompt,refs):
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists() or dest.with_suffix('.log').exists():return
 f=dest.with_suffix('.txt');f.write_text(prompt,'utf8')
 with dest.with_suffix('.log').open('x',encoding='utf8') as log:
  r=subprocess.run([sys.executable,'tools/codex_image.py','--out',dest,'--prompt-file',f,*[val for ref in refs for val in ('--ref',ref)]],stdout=log,stderr=subprocess.STDOUT)
 print(dest,r.returncode,flush=True)
 return r.returncode
def folder(p):return lib/p['characterId']/p['version']
def facejob(pid):
 p=packs[pid];dest=folder(p)/'expressions.png'
 prompt='请绘制电影选角参考用的三联表情照片。第一张是唯一身份原照，第二张为同一人的衣装与发型。只取一位演员，严格保持原图年龄、五官、脸型、肤色、发际线和发饰，衣领及服装严格按第二张。横向宽幅3:1，浅暖灰背景，无文字，无水印，三个等宽相连格，三张都是同一个人物正面肩部以上近照，头顶完整，下巴留白，双眼方向朝镜头，统一柔和自然光和镜头焦距。左侧三分之一开心，眼睛含笑、嘴角自然上扬，真实动人；中间三分之一悲伤，眉心上提、眼含泪光，克制抿唇；右侧三分之一愤怒，眉峰下压，凝视，嘴角紧绷。保持皮肤纹理、身份和身材，禁止磨皮，禁止不同角色、左右反转或多行，原来的三视图不要重画。'
 return generate(dest,prompt,[linkpath(p,'portrait'),linkpath(p,'views')])
if __name__=='__main__':
 pending=[k for k in sorted(packs,key=lambda k:-usage[k]) if packs[k]['status']=='pending' and packs[k].get('views') and packs[k].get('portrait') and not k.startswith('c7_') and not k.startswith(('c72_','c73_'))]
 print(len(pending),pending[:9],flush=True)
 if 'run' in sys.argv:
  with concurrent.futures.ThreadPoolExecutor(3) as pool:
   for i in range(0,len(pending),3):
    results=list(pool.map(facejob,pending[i:i+3]))
    if sum(bool(r) for r in results)>=2:break
