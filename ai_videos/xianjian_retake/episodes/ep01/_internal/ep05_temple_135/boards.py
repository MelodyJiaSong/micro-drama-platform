from common import *
from tools.service_request import RequestLog
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import subprocess

identity={
 C1:"只保留一位青年李逍遥，完全沿用定妆的眼尾与眉梢、高束马尾和两条米白带尾。毛边米麻短袖交领，白内袖接黑褐缠臂，黑宽腰封右前结，深裤绑腿布鞋。脸和双手自然真实。没有包袱或剑鞘。",
 C6:"醉道士只有一位，严格按J43脸，瘦长肩背，眼尾细纹，两撇微翘细髭，下颏尖须，灰布高髻，毛边炭灰交领旧道袍、窄米白里领、褐色布带、布鞋。暗红绳只走本人左肩到左髋。葫芦全画只有一只，不能复制在手和腰上。",
 C36:"一位白苗使者，按原照年轻女子的面容和小巧银饰，同样的暗红头巾、双辫、白袖、黑色窄银边短比甲和蓝腰带。银饰不要扩大。"
}
def packet(n,revision='a',extra=''):
 key=KEYS[n-1]
 cfg=get(Z/'frames.json')[str(n)]
 files=[sources[key]['receipt']['path']]
 memo=[]
 for name in cfg[0]:
  if name in PACK:
   pkg=packs[PACK[name]]
   desc=identity[name]
   for label in ['portrait','views']:
    asset=assets[pkg[label]['id']]
    assert sha(asset['path'])==pkg[label]['sha256']
    files.append(asset['path'])
   memo.append(f'第{len(files)-1}、{len(files)}张是{name}的脸与服装依据。'+desc)
  else:
   a=assets[PROPS[name]]
   assert sha(a['path'])==a['sha256'] and a['status']=='current'
   files.append(a['path'])
   memo.append(f'第{len(files)}张仅取{name}的材质、比例和轮廓，不复制背景与摆法。')
 text=('用第一张实景图作精确的摄影底片，在该实景内拍一个瞬间。底片的镜头、前后景、地平线、建筑开口、地标、植被、明暗和透视不变。横画幅16:9，高清单一电影画面。'+
 '真实的中国古装武侠故事片，柔和细密的胶片颗粒和自然暗部，肌肤纹理和湿润的麻布纤维可见，写实抓拍而非摆拍。光线色温、脚底接触阴影、头发轮廓光与环境一致。'+
 ' '.join(memo)+'\n本镜唯一画面：'+cfg[1]+extra+'\n不画文字、片名、字幕、水印、漫画线条、火花、光晕、黑边、拼版或任何现代物件。人物照片仅作身份参考，不继承原图的姿势、光线或背景。画面外没有旁观者进入。')
 folder=Z/'boards'/key/revision
 return folder,files,text
def create(spec):
 n,version,fix=spec
 folder,files,desc=packet(n,version,fix)
 target=folder/'board.png'
 log=RequestLog(target)
 assert log.path==(E/'_internal/request_log.md').resolve()
 folder.mkdir(parents=True,exist_ok=True)
 prompt=folder/'description.txt'
 stamp=folder/'request.json'
 pf=dict(refs=[dict(path=p,sha256=sha(p)) for p in files],promptHash=hashlib.sha256(desc.encode()).hexdigest())
 if stamp.exists():
  assert get(stamp)==pf,('input changed',n)
  if not target.exists():
   print('already attempted, check status',n,flush=True)
   return False
 else:
  with stamp.open('x',encoding='utf8') as f:json.dump(pf,f,ensure_ascii=False,indent=2)
  prompt.write_text(desc,encoding='utf8')
  args=[sys.executable,'tools/codex_image.py','--out',target.as_posix(),'--prompt-file',prompt.as_posix()]
  for src in files:args.extend(['--ref',src])
  print('start',n,datetime.datetime.now(),flush=True)
  with (folder/'response.log').open('wb') as f:
   ret=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT)
  if ret.returncode!=0:
   print('failed',n,ret.returncode,flush=True)
   return False
 with Image.open(target) as im:
  info=dict(path=target.as_posix(),sha256=sha(target),width=im.width,height=im.height,shot=KEYS[n-1],previewOnly=True)
  im.verify()
 put(folder/'result.json',info)
 print('ok',n,info['width'],info['height'],info['sha256'][:10],datetime.datetime.now(),flush=True)
 return True

if __name__=='__main__':
 _,assets,packs=reg()
 sources=read_source()
 repairs=get(Z/'changes.json') if (Z/'changes.json').exists() else {}
 tasks=[(int(x.rstrip('abcdefghijklmnopqrstuvwxyz')),x[-1] if x[-1].isalpha() else 'a',repairs.get(x,'')) for x in sys.argv[1:]]
 with ThreadPoolExecutor(max_workers=2) as pool:
  for j in range(0,len(tasks),2):
   results=list(pool.map(create,tasks[j:j+2]))
   if not any(results):sys.exit(1)
