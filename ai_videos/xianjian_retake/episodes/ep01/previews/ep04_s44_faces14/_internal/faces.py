import subprocess as sp,sys,concurrent.futures
from pathlib import Path
z=Path(__file__).resolve().parent.relative_to(Path.cwd());prev=z.parents[1]/'ep04_s44_color12/_internal'
art=z/'cast';art.mkdir(exist_ok=True)
refs=sorted((prev/'S44-ST1/upload').glob('*views.png'))
def go(k):
 f=art/['xiaoyao_faces','linger_faces','laolao_faces','linger_views'][k]
 if f.with_suffix('.png').exists():return
 prompt='制作这位演员的三种基本情绪表情板。参考图里是同一个演员，请严格保留原演员脸型五官、年龄、发型发饰、衣领与肤色。真人摄影，横向宽幅2:1，左中右三列完全等宽，各一张锁骨以上正面肖像，三个头一样大、眼睛同一水平线，头顶发髻完整，浅暖灰纯色背景、同样的柔和光线。顺序必须严格遵守：左列开心，眉眼舒展，嘴角上扬露出自然笑容，双眼笑弯；中列悲伤，眉头内侧上抬，泪光盈眶，嘴角下垂，忍泪；右列愤怒，眉头下压紧锁，目光锐利，咬紧牙关。三个表情明显不同、典型而真实，避免夸张变形。不出现文字、水印、手部、其他人物或边框。'
 p=f.with_suffix('.txt');p.write_text(prompt,'utf8')
 with f.with_suffix('.log').open('w',encoding='utf8') as log:
  r=sp.run([sys.executable,'tools/codex_image.py','--out',f.with_suffix('.png'),'--prompt-file',p,'--ref',z.parents[1]/'ep04_s44_stage13/_internal/cast'/f.with_suffix('.png').name],stdout=log,stderr=sp.STDOUT)
 print(k,r.returncode,flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(go,[1,0,2]))

