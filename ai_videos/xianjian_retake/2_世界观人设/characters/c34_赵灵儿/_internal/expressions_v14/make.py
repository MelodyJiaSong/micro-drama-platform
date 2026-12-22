from pathlib import Path
import os,sys,subprocess,time,json,hashlib,re,shutil,zipfile,concurrent.futures as cf
from PIL import Image
w=Path(__file__).resolve().parent
c=w.parents[1];root=c.parents[4];os.chdir(root)
dest=c/'赵灵儿表情对照第十轮'
web=c.parents[2]/'episodes/ep01/previews/arc_v4_cast/linger10'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rel(f):return f.relative_to(root).as_posix()
def save(f,obj):f.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
original=Path('C:/Users/light/Downloads/exec-d15b5fd8-1993-4f25-9351-c38437c5679c.png')
base=w/'source.png'
if not base.exists():shutil.copyfile(original,base)
assert sha(base)==sha(original)=='d152b00f09a6fce4aa985ab9f79609d7eacb1ee9ccf650bc9141a8d964a8a60d'
brief=[
('原角度 · 含笑','脸的角度、肩膀、发梢、鼻尖位置全部和参考图重合。只把眼神变得更亲切，原来微翘的嘴角再上扬一点点。克制、嘴唇轻合。'),
('正面 · 凝望','相机高度不变，身体不变。只让她把脸从参考角度小幅转正，双眼平视镜头，静静等待，嘴角仍是原照的弧度。'),
('向右轻转 · 会意','只将脸从参考角度转向画面右边约十五度，双眼带着笑意又看回镜头，闭唇的嘴角一边微微上扬，像是猜到了答案。'),
('左斜侧 · 好奇','顺着原照片的方向再向画面左边转一点点，到约四十度。视线抬高少许看左边画外，眉头舒展，双唇分开一线，像在听一件趣事。'),
('低头 · 腼腆','保持原来左右方向，只轻轻低下头，眼睫垂下，双眼望向下方，像听到一句夸奖，抿起很浅的笑。面颊不要鼓起。'),
('微仰 · 见到故人','脸朝向不变，下巴略抬一点，目光向画面左上方，认出了久别的朋友，眼睛有光，笑意渐开，微微露出一点上齿。'),
('向右斜侧 · 细听','头部向画面右方转到四十五度，略微侧耳，眉眼平和，视线望向右前方，安静认真地听。肩膀只跟随一点。'),
('左侧影 · 远眺','转成鼻尖朝画面左方的接近九十度正侧脸，仅一只眼睛可见。眼睛平视远方，嘴角自然放松微扬。真实温和的鼻唇侧面轮廓。'),
('回头 · 招呼','上身转向画面右侧，头转回来，在左肩附近回看镜头。面部向画面左转的角度与原照片相近。她刚要轻声招呼，双唇刚分开，面露微笑。'),
('原角度 · 开怀','完整保留原来头部方向和肩膀位置。她真心笑了起来，眼下自然挤出细微笑纹，眼睛弯起来，微露整齐的上排牙齿，流露温暖的快乐。')]
def name(i):return 'LY'+str(11+i)
def run(i,v=1):
 key=name(i)+(f'_r{v}' if v>1 else '')
 out=w/(key+'.png');log=out.with_suffix('.log')
 if out.exists()or log.exists():return
 prompt="""请直接编辑所附的这一张照片，像同一次拍摄相隔一瞬的另一张底片。只做以下一项表演变化，其余像素尽可能不变。
"""+brief[i][1]+"""
最重要的是一眼能认出原照片里同一个人。逐一对齐她原有的脸宽和面部比例、眉毛的粗细弧度、内眼角和外眼角位置、眼皮褶皱、瞳孔大小、鼻翼宽度、鼻尖形状、唇峰与下巴。禁止美颜整形、放大眼睛、拉高鼻梁、缩窄脸颊、削尖下巴、重画妆容或套用其他明星脸。保留真人皮肤细节。
构图和造型严格延续原图。竖幅 2:3，发顶至腰带下方的同景别相片。发型仍是原照偏分梳向脑后的低盘髻，保留脸周细碎发丝、浅青玉簪和水滴玉耳坠、白色暗花交领上衣的浅青色双缘、浅青腰带与结。保持原来的暖灰摄影棚背景、柔和正面光与画左发丝边光。一张照片，一个人，画面干净，无文字、无分格。"""
 if v>1:prompt+='\n请尤其注意原图真实眼距与鼻唇比例，维持同一镜头焦距。'
 f=out.with_suffix('.txt');f.write_text(prompt,encoding='utf8')
 with log.open('x',encoding='utf8')as h:
  r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(f),'--ref',rel(base)],stdout=h,stderr=subprocess.STDOUT)
 print(time.strftime('%H:%M:%S'),key,r.returncode,out.exists(),flush=True)
if __name__=='__main__':
 save(w/'brief.json',dict(source=sha(base),original=str(original),brief=brief))
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(run,[0,1,9,3,4,2,5,6,7,8]))
