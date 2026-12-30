import subprocess as sp,sys,concurrent.futures
from pathlib import Path
z=Path(__file__).resolve().parent.relative_to(Path.cwd());prev=z.parents[1]/'ep04_s44_faces14/_internal'
def go(k):
 f=z/'cast'/['xiaoyao_faces','linger_faces'][k]
 if f.with_suffix('.png').exists():return
 art=['左侧男演员英俊洒脱有灵气，嘴角略不对称，微微上扬的弧度带一点自信顽皮的少年意气，嘴唇自然轻启只露少许整齐上齿，不大张嘴。眼神清澈生动、眼睛保持睁开有高光，眉头舒展，干净利落的下颌线，像看见喜欢的人忍不住笑起来。','左侧女演员温柔清丽、灵动明媚，眼含笑意有一点点羞怯，水润的杏眼自然睁开保留瞳孔高光，眼尾和嘴角一起柔和上扬，唇色自然，轻轻抿唇甜笑，嘴角有柔软小梨涡，面颊微微抬起，清纯自然，像初见心上人。'][k]
 prompt='局部修订第一张真人表情板。只精修左侧开心表情，必须是原演员，第二张为该演员五官比例参考。'+art+'不挤眼，不露牙龈，不要夸张大笑，不要塑料磨皮和网红妆。严格锁定同一个人的骨相、眉眼鼻唇、发型头饰、衣领、光线和背景。中列悲伤和右列愤怒完全保留第一张原表情，不改顺序。仍交付一张宽横版无字三联表情板，三列等宽，尺度一致，头顶发饰完整，下至锁骨，真实电影肖像摄影，细腻肤质，不加文字边框。'
 p=f.with_suffix('.txt');p.write_text(prompt,'utf8')
 with f.with_suffix('.log').open('w',encoding='utf8') as log:
  r=sp.run([sys.executable,'tools/codex_image.py','--out',f.with_suffix('.png'),'--prompt-file',p,'--ref',prev/'cast'/f.with_suffix('.png').name,'--ref',prev.parents[1]/'ep04_s44_stage13/_internal/cast'/f.with_suffix('.png').name],stdout=log,stderr=sp.STDOUT)
 print(k,r.returncode,flush=True)
with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(go,[0,1]))
