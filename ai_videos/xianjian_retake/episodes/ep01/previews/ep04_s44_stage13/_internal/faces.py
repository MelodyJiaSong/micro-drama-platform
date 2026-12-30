import subprocess as sp,sys,concurrent.futures
from pathlib import Path
z=Path(__file__).resolve().parent.relative_to(Path.cwd());prev=z.parents[1]/'ep04_s44_color12/_internal'
art=z/'cast';art.mkdir(exist_ok=True)
refs=sorted((prev/'S44-ST1/upload').glob('*views.png'))
def go(k):
 f=art/['xiaoyao_faces','linger_faces','laolao_faces','linger_views'][k]
 if f.with_suffix('.png').exists():return
 if k==3:
  prompt='精修参考图中的同一位成年古装女演员三视图，完整保留人物身份与脸型五官、发型发簪发带、蓝色背心白色长裙白色鞋、影棚背景和原有正侧背排列。调整全身头身比例，三视图同步把整个头含头发等比缩小约10%，衔接真实自然的颈肩和成年女性身材，头顶到下巴为全身的1/7.5左右。不要单独缩五官，不要改变面容，不要改变服饰细节。横幅3:2，三列等高同尺度，同一地面，留完整鞋底和头顶，真人摄影，无文字无边框。'
 else:
  mood=['左边听见喝止，吃惊警觉，嘴微张；中央略低头拱手请求，眉心轻蹙、目光诚恳；右边听到威胁，收起笑意，咬紧下颌，紧张克制。','左边闻声回头的惊讶，眼睛稍睁大；中央着急护人，眉心微收，张口要解释；右边软下语气替人求情，眉头微抬、眼神恳切。','左侧严厉喝止，眉压低，嘴张开训问；中央担心孙女，眼神柔和且忧虑，眉心微蹙；右边警惕审视，抿唇、眼睛微眯，目光锐利。'][k]
  prompt='以给定三视图唯一演员为准，制作真人摄影面部表演参考板，一张横向宽图，宽高比约2:1，三列等宽无缝排开，每列一个同一位演员的锁骨以上大特写，三张脸一样大。完整露出发髻、头饰和下巴，脸部细节清楚，保留原图五官比例、肤色、年龄、发型和服装。柔光中性浅暖灰棚拍背景，真实皮肤纹理。三列都是正脸略偏向画面'+('左' if k==2 else '右')+'，两眼可见，绝非侧背三视图。三种表情要一眼可辨，表演自然。'+mood+'不要加入旁人、手部、道具、文字、边框、标记。'
 p=f.with_suffix('.txt');p.write_text(prompt,'utf8')
 with f.with_suffix('.log').open('w',encoding='utf8') as log:
  r=sp.run([sys.executable,'tools/codex_image.py','--out',f.with_suffix('.png'),'--prompt-file',p,'--ref',refs[k if k<3 else 1]],stdout=log,stderr=sp.STDOUT)
 print(k,r.returncode,flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(go,[3,1,0,2]))
