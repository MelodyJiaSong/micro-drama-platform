from pathlib import Path
import os,sys,subprocess,time,json,hashlib,re,shutil,zipfile,concurrent.futures as cf
from PIL import Image
w=Path(__file__).resolve().parent
c=w.parents[1];root=c.parents[4];os.chdir(root)
old=w.parent/'expressions_v15'
refs=c/'赵灵儿表情对照第十一轮'
dest=c/'赵灵儿表情对照第十二轮'
web=c.parents[2]/'episodes/ep01/previews/arc_v4_cast/linger12'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rel(f):return f.relative_to(root).as_posix()
def save(f,obj):f.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
def read(f):return json.loads(f.read_text(encoding='utf8'))
base=refs/'LY21.png'
assert sha(base)==read(old/'check.json')['images'][0]['image']=='9256fa9bdf8fbe2867852c099d2656840db724d97a18266de7beab84edfe3cce'
brief=[
('盈盈浅笑','她静静注视镜头，两边唇角轻盈上挑，闭唇的弧度比原图清晰一分，唇中央饱满柔软，眼波温柔澄亮。像见到喜欢的人，笑意刚浮出来。'),
('抿唇偷笑','她在忍住一个小秘密，眼神俏皮地朝画面右边瞟一点点，抿着双唇，嘴角悄悄翘起，嘴唇中部轻轻压在一起，露出很浅的梨涡，不露齿。'),
('垂眸含羞','被心上人夸得害羞了，脸的方向不动，眼睫垂下，目光轻轻落向画面左下，双唇轻合，嘴角弯出清楚的温柔笑弧，微带羞意。'),
('会心一笑','眼睛直视镜头，像一眼识破小把戏。画面右边的嘴角比另一边多翘一点，俏皮而温暖的非对称闭唇笑，同侧眉梢轻抬，灵气十足。'),
('含笑欲语','她对着镜头正要说一声“好呀”，唇角微微上扬，嘴唇中央很自然地松开一道极窄的小缝，只透出一点齿色，唇峰清秀，双眸清亮舒展，笑意轻柔。'),
('初绽','一朵花刚绽开般的笑，目光仍在镜头，双眸清澈，眼底泛起喜悦。双唇自然弯成细小的月牙，轻轻露出中间两颗上齿的一点边缘，嘴角向上而不向两侧拉，轻盈明媚。'),
('欣喜抬眼','听到熟悉的声音，一瞬间抬眼望向画面左上方，双眸发亮。嘴角明显上扬，双唇小幅张开，隐现上齿，兼有惊喜和甜美，像要笑着应声。'),
('眉眼弯弯','直视镜头，眼尾弯起柔美的笑弧，眼睛像两轮月牙仍看得清瞳仁。上扬的嘴角和轻轻合住的唇线构成一个幸福饱满的笑。完全不露齿。'),
('嫣然一笑','她看向镜头，被一句情话逗笑，眉眼舒展，笑得明媚大方。小巧的弧形笑口露出中间四颗上齿的一小半，下唇柔和，眼中有光，清丽动人。'),
('笑出声','她刚被逗得笑出声的一瞬间，目光朝镜头，眼尾俏丽弯起，瞳仁清晰有光。下颌极轻地放松，双唇自然张开，唇间有小小的暗隙，露出整齐的上齿，不露牙龈。嘴角往上扬，笑口纵向舒展，避免横向咧开。')]
def name(i):return f'LY{i}'
def run(i,v=1):
 key=name(i)+(f'_r{v}' if v>1 else '')
 out=w/(key+'.png');log=out.with_suffix('.log')
 if out.exists()or log.exists():return
 prompt="""请局部编辑所附这张真人照片，只替换她的微表情。以原片同一位女子的清丽五官为首要条件，捕捉下列这一瞬间的笑容。
"""+brief[i-31][1]+"""
最重要的是一眼认出原图这张脸。保留原有的脸宽、眉眼间距、眼型、鼻尖鼻翼、唇峰唇厚、下颌线、下巴与肤质，让面中放松，脸颊自然，不用力挤眼，不牵宽鼻翼，不把嘴横向拉宽，不改变妆容，不磨皮，不整形。请把表情涉及的眼睑、嘴唇和脸颊以外的区域视为锁定的原始照片。头和肩膀的位置、头的大小和朝向、摄影机、双髻白珠花和浅蓝丝带、水滴玉坠、蓝色三对盘扣织锦短比甲、白色交领宽袖、浅蓝腰绳及背景光线完全照原图保留。单张同景别竖版2:3，无拼图无文字。"""
 if v>1:prompt+='请严格保持鼻子形状、原来的脸部线条和原来的视角。'
 f=out.with_suffix('.txt');f.write_text(prompt,encoding='utf8')
 with log.open('x',encoding='utf8')as h:
  r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(f),'--ref',rel(base)],stdout=h,stderr=subprocess.STDOUT)
 print(time.strftime('%H:%M:%S'),key,r.returncode,out.exists(),flush=True)
if __name__=='__main__':
 save(w/'brief.json',dict(source=sha(base),brief=brief))
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(run,map(int,sys.argv[1:])))
