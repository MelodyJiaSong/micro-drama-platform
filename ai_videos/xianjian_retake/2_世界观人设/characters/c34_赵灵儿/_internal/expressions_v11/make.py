from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,subprocess,json,os,hashlib
work=Path(__file__).resolve().parent
c=work.parents[1];root=c.parents[4]
os.chdir(root)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
locked=json.loads((work.parent/'lock60/decision.json').read_text(encoding='utf8'))
base=root/locked['source'];portrait=work.parent/'lock60/look0.png'
assert locked['selected']=='ZL60' and sha(base)==locked['sha256']
noses=[
('小巧翘鼻','将原本圆钝的鼻头改得更小巧，缩短鼻尖向下的长度，鼻尖向上轻翘，鼻翼紧凑而小，鼻孔只露一点点自然阴影，鼻梁有柔和的凹弧。'),
('秀直窄鼻','比原版更细长秀气的直鼻，山根到鼻尖的高光是一条细直线，鼻背线条利落，两边鼻翼明显收拢，鼻尖精巧而窄，鼻尖末端平直。'),
('柔圆水滴鼻','鼻梁自然低缓，鼻头轮廓像一颗小水滴，饱满圆润、鼻尖高光呈小圆点。两侧鼻翼是舒展的柔和小弧线，略宽于原图，元气甜美。'),
('立体高鼻','鼻根稍高，鼻梁更加挺拔立体，鼻头有清晰对称的两个转折面，鼻尖微扬而略有棱角，鼻翼贴合，明艳英气。'),
('秀短花瓣鼻','缩短鼻身，柔和宽平的山根，鼻背底部宽度比顶部略宽，鼻头小而秀短，鼻翼弧线如花瓣轻轻展开，鼻底线平缓，清纯娇憨。')]
lips=[
('樱桃唇','嘴的宽度比原图明显缩小，偏小巧玲珑。上唇有清晰的双峰及正中唇珠，下唇正中饱满，两头迅速收细，轻翘的嘴角，宛如一粒小樱桃。'),
('菱形唇','嘴型由原图的圆弧改成古典的精致菱形，唇峰边界清晰如小巧的M，两侧略薄，唇缝有细微波浪，下唇中央有清晰而圆润的转折。'),
('月牙唇','唇形横向明显舒展，上唇轻薄平滑、唇峰低，下唇如一弯浅月牙，唇缝形成轻盈漂亮的向上弧线，两端修长翘起，宛如天生微笑。'),
('花瓣唇','上唇比原图明显丰润，温柔的宽唇峰有两片花瓣般的饱满轮廓，上下唇厚度接近，嘴宽中等，唇角向上轻收。'),
('小弓唇','中等偏窄的小嘴，双唇峰靠近唇心，中间有明显的小凹弧，唇珠微凸，两侧细巧上挑，唇线如一把精美的小弓。'),
('舒展笑唇','嘴的横向宽度明显增加，唇角向脸颊两侧舒展，唇峰柔缓，嘴角自然高于唇心，薄薄的上唇和饱满的下唇形成明朗不刻意的笑弧。'),
('蜜桃唇','相比原图更加饱满柔软的双唇，嘴宽适中，淡化唇峰锐角，上唇呈温柔圆弧，下唇丰盈圆润，嘴角轻轻翘起，天然桃心的轮廓。'),
('微翘猫唇','嘴型略窄，上唇中央有明显唇珠，唇缝线在中央轻轻下探，左右勾起两个小弧，末端可见两个轻巧上扬的小尖角。小猫一样机灵俏皮。'),
('长弧唇','略宽的嘴型，唇峰之间距离舒展，上下唇轮廓精致偏薄，长而优美，唇缝如一笔漂亮流畅的浅弧，上翘的唇尾，清丽大方。'),
('饱满心形唇','明晰的心形唇峰，口裂比原版略短，上下唇厚实感明显增加，柔软的下唇在中央饱满、边缘柔顺，唇角平滑上提，甜润大方。')]
options=[(l[0],noses[i%5][0])for i,l in enumerate(lips)]
def make(i):
 n=i-71
 f=work/f'ZL{i}.png';log=f.with_suffix('.log')
 if f.exists()or log.exists():return
 prompt=f"""对附件作局部五官重新设计。这是仙侠剧女主角赵灵儿的选角推敲，成年中国女演员的写实电影定妆照。保留这位演员从眼睛以上的长相和发型，还有外脸轮廓，但必须重塑鼻子与双唇的形状，使两处几何轮廓在正视图中与原照有清楚可辨的变化。以重新设计鼻嘴后的漂亮、明媚、幸福、灵动、自然真实为首要目标。
鼻部全新设计为{noses[n%5][0]}：{noses[n%5][1]}
嘴部全新设计为{lips[n][0]}：{lips[n][1]}
请把这些具体形状清楚落实到鼻头轮廓、鼻翼宽度、唇峰、唇线和嘴的宽窄上。鼻下沟柔和，鼻翼旁阴影浅淡，唇色统一为自然淡玫瑰粉。嘴唇轻轻自然合拢，脸部肌肉完全放松，嘴角天生带一点上扬的柔和弧度，不用力笑，不露齿，不噘嘴，眼神有被爱包围的从容明亮，平静时也有甜意。
一张独立正方形1:1高清彩色真人照片，严格保持附件正面平视角度和构图，头端正、眼睛平齐、鼻梁垂直居中，视线对着镜头。保留她原有的清亮杏眼、眉毛、纤巧的下颌线、秀气下巴与原本的脸宽。面部主体足够大。原图的双髻白珠花淡蓝飘带、乌黑长发、宝蓝色暗花无袖长比甲、浅蓝滚边的白交领和蓝盘扣，背景和打光保持原图的浅青湖面、虚化竹影、柔和自然天光。清透真实肌肤质感。单人单幅，不出现任何文字、标记或分屏。"""
 txt=f.with_suffix('.txt');txt.write_text(prompt,encoding='utf8')
 rel=lambda p:str(p.relative_to(root))
 cmd=[sys.executable,'tools/codex_image.py','--out',rel(f),'--prompt-file',rel(txt),'--ref',rel(portrait)]
 with log.open('x',encoding='utf8')as h:r=subprocess.run(cmd,stdout=h,stderr=subprocess.STDOUT)
 print(f.stem,r.returncode,f.exists(),flush=True)
if __name__=='__main__':
 (work/'brief.json').write_text(json.dumps(dict(options=options,noses=noses,lips=lips),ensure_ascii=False,indent=1),encoding='utf8')
 with ThreadPoolExecutor(5)as pool:list(pool.map(make,[71,76,72,77,73,78,74,79,75,80]))
