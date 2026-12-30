from pathlib import Path
import subprocess as sp,sys,concurrent.futures
z=Path(__file__).resolve().parent.relative_to(Path.cwd())
art=z.parents[4]/'2_世界观人设/characters'
x=art/'_internal/casting/G001/v6/X48.png';neutral=art/'c1_李逍遥/_internal/recast_X48/eye_review/X48B.png'
ly=art/'c34_赵灵儿/赵灵儿人物卡_LY45/LY45.png'
body=z.parents[1]/'ep04_s44_smiles15/_internal/cast/linger_views.png'
common='第一张是唯一镜头与人物原照。请仅改变第一张照片里同一位22岁青年演员的情绪，不改变原片中眉眼、鼻唇骨相与头脸比例，第二张是同一人已选定的X48 B脸部基准，眉形、眼睛开合度、眼下肤色、鼻梁和下颌以第二张为准。严格保持第一张原有的画面比例4:5竖图、腰部以上取景、户外细碎树影和木屋、侧后方照亮发丝的春日阳光，头顶马尾根米白布条、蓬松乌黑碎刘海、米色粗麻交领、白内袖、黑腰封完全一致。必须保留第一张选角原照的清俊少年侠气，俊朗剑眉，明亮杏眼，挺直鼻梁，流畅收窄的下颌，清爽肤色与真实皮肤质感。不要拉长脸，不加重眼下阴影、黑眼圈、皱纹、胡茬或颧骨。人像真实自然，不要磨皮网红妆，不要漫画感。单人单幅，无字。'
jobs=[('linger_views',[ly,body],'第一张的最左正脸和中间侧脸是唯一的定妆身份依据，第二张是需要修正的全身衣装三视图。局部修订第二张，显著提升左列正脸的还原度，面部严格沿用第一张左列的原演员，逐一对齐眼距、瞳色、圆润杏眼的弧线、自然平眉、鼻尖、唇形、下颌、发际线和脸颊柔和弧度。眼睛正看镜头，抿唇自然的中性表情。不要变成长脸、尖下巴或放大眼睛。正、侧、背全身三人形态是同一个演员，全身头顶到下巴占全高约1/7.5，保持第二张已经调好的头部大小、肩宽、身材、姿势、三列位置、侧背面、白珠花发饰、深蓝短比甲、白交领长裙、腰带、双脚、原暖灰影棚背景和光线。保留发顶到鞋底完整全身，不要拼进特写。宽横幅3:2，尽可能高清，给足脸部细节。无字无标记。'),('sorrow',[x,neutral],common+'表演悲伤，克制隐忍：他刚听到一个令人伤心的消息，嘴角笑意消失，闭唇轻抿，双眼仍清澈，眼中轻微泪光，眉心内侧略抬，眼神黯然。保留原片微侧的脸，目光略垂。不痛哭，不八字眉，不皱成一团。'),('anger',[x,neutral],common+'表演愤怒，少年侠客看到不平之事，直视前方，眼神锋利，原本舒展的剑眉略向眉心压下，嘴角收紧，咬住后槽牙，下颌绷紧，神态冷峻坚定。克制的怒气，英俊挺拔。不要低头翻眼、咆哮、龇牙或夸张蹙眉。')]
def run(job):
 name,refs,prompt=job
 f=z/'cast/active'/name;out=f.with_suffix('.png')
 if out.exists():return
 p=f.with_suffix('.txt');p.write_text(prompt,'utf8')
 with f.with_suffix('.log').open('w',encoding='utf8') as log:
  r=sp.run([sys.executable,'tools/codex_image.py','--out',out,'--prompt-file',p,'--ref',refs[0],'--ref',refs[1]],stdout=log,stderr=sp.STDOUT)
 print(name,r.returncode,flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(run,jobs[1:]))

