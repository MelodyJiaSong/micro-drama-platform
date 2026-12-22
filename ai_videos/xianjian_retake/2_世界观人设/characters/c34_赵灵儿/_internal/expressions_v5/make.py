from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,sys,subprocess,json
work=Path(__file__).resolve().parent
c=work.parents[1];chars=c.parent;root=chars.parents[3]
os.chdir(root)
game=c/'_internal/game.png'
original=chars/'_internal/casting/G189/v8/ZL10.png'
options=[
('清莲','沿用原照的细致五官和面部轮廓。修正原本容易显忧愁的眉眼受力：两眉眉头放平，眉尾平缓舒展，淡化眼底暗影，微笑时外眼角明亮。静下来嘴角也自然向上。'),
('杏雨','小巧圆润的鹅蛋脸，圆杏眼，眼瞳乌润温柔，内双，平缓的细长眉，小巧俏鼻，饱满自然的唇珠。面颊有柔软的弧线，笑时一侧有浅浅梨涡。气质明丽亲和。'),
('晴岚','端丽的古典江南美人。眉如远山，清澈长杏眼，内眼角精致，外眼角轻提，鼻梁秀直，下唇柔润，流畅略修长的卵形脸。自带清甜笑意，恬静时也有光彩。'),
('初荷','清秀的短鹅蛋脸，额前少量轻盈薄刘海，眉峰柔和，大而有神的清亮眼睛，眼尾圆润，唇形如小小菱角。笑起来上颊轻轻鼓起，笑眼极甜。亲切而有灵气。'),
('照水','非常清丽脱俗的东方古典美。额头清爽，柔软乌黑的弯眉与纤长的丹凤眼，眼神澄净，鼻尖精美，花瓣形上唇，略宽的柔和下颌。灵巧在眼神流动中流露，不冷艳。'),
('桃夭','温润丰盈的心形脸，眉眼间距舒展，乌黑明亮的桃花形笑眼，睫毛纤长，笑时眼睛微弯如新月。脸颊有一点自然桃粉和小酒窝，极美又落落大方。'),
('晨星','五官分明的清艳美人，柔和英气的长平眉，开阔灵动的黑眸，清秀立体的山根与小鼻尖，线条清晰的微笑唇，不削尖的下巴，面容坦率晴朗。看穿别人心事时眼神格外俏皮。'),
('玉兰','饱满的古典椭圆脸，端正对称的鹅卵石轮廓，有古画里温润如玉的气韵。眼距自然略宽，水杏眼，柔软的双眼皮褶，柔和秀鼻、下唇略丰，笑时自然露出一排整齐上齿。'),
('灵犀','乌亮的瞳仁、微微上扬的灵巧猫眼，纤细轻盈的小弓眉、圆润的鼻头与清晰唇峰，精致小脸配饱满脸颊。笑容里有会藏小秘密的狡黠。依然柔婉天真，眉梢一动就很有戏。'),
('云舒','在原照的基础上重新选一张更舒展明艳的脸，眉间开阔，双眼亮而清澈，眼尾似笑，鼻唇秀美，弱化中面部的忧郁和倦意，柔润的脸颊和圆弧下颌。明净大气，温暖从容中忽然流露顽皮。')]
def make(i):
 title,look=options[i-11]
 ident=f'ZL{i}';dest=work/(ident+'.png');log=dest.with_suffix('.log')
 if dest.exists()or log.exists():return
 ref=original if i in (11,20)else game
 hint='附件是之前的真人造型，保持发髻服装、湖边环境和摄影质感。'if ref==original else '附件为原作游戏截图，只参考右下角头像的古装色彩和东方神韵，独立设计一张真实的中国演员的脸，完全真人摄影。'
 prompt=f"""制作一张古装仙侠剧真人选角表演照。整体为方形1:1四宫格，严格均分两行两列，分隔线在正中心，画面彼此紧贴。每格是同一位成年中国女演员在同一场戏里的不同表情。四格均为独立、单人、正方形的头肩特写，双髻到锁骨都在格内，人脸占画面大半。完全无文字无标号无拼贴边框。
{hint}这位二十出头的东方古典美人，第一印象是令人眼前一亮的美丽，接着感到可亲可爱的甜意，最后才从目光里看出聪明机灵。{look}
四格同一位真人，保持眉眼间距、五官比例、脸型、妆发完全一致。乌黑长发，左右各一只小发髻，点缀白色小珠花，淡蓝色发带，几缕发丝掠过耳边，白色交领宝蓝暗纹比甲。柔光均匀照亮眼底与下颌，明澈有眼神光，皮肤有真实的细腻纹理，唇色淡红，清透淡妆，白日湖畔有远山、白莲、碧水，浅景深，85毫米人像镜头，眼睛锐利对焦。真实演员自然表演，不磨皮不网红妆。
左上：平视正脸，静静听人说话，唇轻合，眉心舒展，不笑也温暖明丽。右上：偏头约十五度，听见朋友说笑，眼角弯起，露齿开怀真笑。
左下：脸转向画面右方二十五度，眼睛回看左边的人，像已猜出逍遥的玩笑，轻挑一侧眉，嘴角一抿忍住笑，可爱机敏。
右下：脸转向画面左边三十度，听到来人说急事时专注抬眼，嘴唇自然微启，仿佛想到办法马上就要答话，温柔果断。眉心始终平展，眼神坚定清澈。神情绝无哀怨，不皱眉，不垂嘴角，不噘嘴，不流泪，避免戏剧化夸张。"""
 dest.with_suffix('.txt').write_text(prompt,encoding='utf8')
 cmd=[sys.executable,'tools/codex_image.py','--out',str(dest.relative_to(root)),'--prompt-file',str(dest.with_suffix('.txt').relative_to(root)),'--ref',str(ref.relative_to(root))]
 with log.open('x',encoding='utf8')as h:
  r=subprocess.run(cmd,stdout=h,stderr=subprocess.STDOUT)
 print(ident,r.returncode,dest.exists(),flush=True)
if __name__=='__main__':
 (work/'brief.json').write_text(json.dumps(options,ensure_ascii=False,indent=1),encoding='utf8')
 with ThreadPoolExecutor(5)as pool:list(pool.map(make,[11,12,13,14,15,16,17,18,19,20]))
