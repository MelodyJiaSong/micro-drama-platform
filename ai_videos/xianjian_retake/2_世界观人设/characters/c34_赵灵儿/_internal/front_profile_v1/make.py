from pathlib import Path
import hashlib,os,json,sys,shutil,subprocess,re,time,concurrent.futures as cf,zipfile
from PIL import Image
w=Path(__file__).resolve().parent
c=w.parents[1];root=c.parents[4];os.chdir(root)
dest=c/'赵灵儿正侧面选角第一轮'
web=c.parents[2]/'episodes/ep01/previews/arc_v4_cast/linger14'
prev=c/'赵灵儿人物卡_LY40与LY31'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rel(f):return f.relative_to(root).as_posix()
def save(f,obj):f.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
def read(f):return json.loads(f.read_text(encoding='utf8'))
original=Path.home()/'Downloads/exec-d15b5fd8-1993-4f25-9351-c38437c5679c.png'
ref=c/'赵灵儿表情对照第十轮/source.png'
assert sha(original)==sha(ref)=='d152b00f09a6fce4aa985ab9f79609d7eacb1ee9ccf650bc9141a8d964a8a60d'
def key(i):return 'LY'+str(i)
choices=[
'完全忠于原片的自然版本。保留她真实的五官间距、鼻尖高度、原有的小唇峰和唇间淡淡的微笑。不要任何修容，不要对称化美颜。',
'眉眼清亮。按原图上眼睑较圆的弧度，眼皮褶皱很浅，黑眸清透，眼睛保有原片的纵向开度。眉毛轻柔微弯。山根低而自然，鼻尖干净小巧，弱化鼻梁转折，唇角很轻地向上。',
'浅山根和柔和侧面。把参考里被光线隐去的山根理解为更平缓的凹弧，鼻尖圆润但不翘，侧面上唇有极轻前突，下巴自然退一点。眉眼清秀舒展，保留唇珠与温柔的嘴角。',
'秀挺而清冷。鼻背比原照看起来更直一些但不加高，鼻尖不向上翘，轮廓清晰。眉尾稍平，眼尾舒展，唇角只扬起一点点，目光明亮安静。面部线条干净，不削尖下巴。',
'灵动俏丽。保留原照片的杏眼，眼尾轻轻抬起，眉峰柔和。小鼻尖微微上挑，鼻翼窄而自然。嘴角带一点不对称的俏皮笑意，唇峰柔和，颊部放松。',
'温婉柔美。眼尾略平，眼睛自然圆润且带柔光，眉眼间距稍松；侧面鼻尖柔和，唇形略饱满，下唇有清楚的圆弧，嘴角不横拉，保留原照片的秀美下颌。',
'细致的鼻唇层次。山根和鼻尖高度都取适中，鼻下至唇峰距离稍短，双弧唇峰和唇珠更分明，嘴唇小巧，像刚刚抿起的温暖笑意，面中紧凑，眼神专注。下颌柔和收束。',
'明丽开阔。保留眉毛的自然厚度，眼睛明亮，外眼角向外舒展。鼻背自然直，鼻头略钝小，唇形舒展，微笑弧度清楚，眼睑舒展不挤眼，侧脸柔和秀丽。',
'清秀鹅蛋脸。面部线条顺着原片稍微延长一点，轮廓纤秀，下颌到下巴是柔软的过渡。眉形轻弯，圆杏眼，鼻尖小巧自然，唇形秀气，嘴角细微上扬，有一种安静的亲切感。',
'轻盈甜美。眉眼更接近原照片中朝镜头一侧的清亮眼神，眉尾轻挑，眼神有笑意。鼻尖柔软短小，唇中央微微丰润，唇角自然弯翘，面颊有极浅的笑窝，不挤苹果肌。']
def run(i,v=1,extra=''):
 k=key(i)+(f'_r{v}'if v>1 else '')
 out=w/(k+'.png');f=out.with_suffix('.txt');log=out.with_suffix('.log')
 if out.exists()or log.exists():return
 prompt="""以唯一所附的真人原照为依据，编辑成同一位女子的三联近景定妆照。目标是从原照三分之二侧转的脸还原到真正的正面和两边正侧面，三个角度必须是同一张脸、同一瞬间、同一表情。不要沿用附件的斜脸角度。
横向宽幅照片，分成三个等宽竖栏，边缘贴合，无边框，无空隙，绝对无文字。每一栏恰好一人，都是发顶到锁骨的脸部特写，仅露肩头和衣领；脸尽量大且三栏同一尺度、眼睛在同一水平线上，发顶、下巴、鼻尖完整。第一栏在最左：严格正脸，瞳孔直视镜头，两耳都能看见，鼻子在正中央。第二栏在正中：严格向画面左看九十度，鼻尖朝画面左边，仅一只眼睛可见。第三栏在最右：严格向画面右看九十度，鼻尖朝画面右边，仅一只眼睛可见。中栏和右栏的后脑勺彼此相邻，鼻尖朝相反方向。绝对不要有两个同方向侧面。
对齐原照片的五官比例、饱满清澈的眼睛、眉眼间距、鼻翼宽度、唇峰和下巴，原片里双唇轻合、似笑非笑的神态，避免夸张甜笑和眯眼。不瘦脸，不垫鼻梁，不换成别的明星，不网红妆。只在原片无法确定的角度上有如下具体取舍。
"""+choices[i-41]+"""
仙灵岛蓝白服饰：保留原照片偏分发际线和鬓角碎发，去掉玉簪与低盘髻。黑发半披，两侧各一枚小巧环髻，白珠花、浅蓝垂带，原有水滴玉耳坠。白交领，靛蓝色暗花比甲，浅蓝滚边。三栏沿用原图暖灰摄影棚、柔和自然光、真实电影定妆照皮肤质感，镜头平视。"""+extra
 f.write_text(prompt,encoding='utf8')
 with log.open('x',encoding='utf8')as h:
  r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(f),'--ref',rel(ref)],stdout=h,stderr=subprocess.STDOUT)
 print(time.strftime('%H:%M:%S'),k,r.returncode,out.exists(),flush=True)
if __name__=='__main__':
 save(w/'source.json',dict(original=str(original),ref=rel(ref),sha256=sha(ref),approaches=choices))
 with cf.ThreadPoolExecutor(4)as pool:list(pool.map(run,map(int,sys.argv[1:])))
