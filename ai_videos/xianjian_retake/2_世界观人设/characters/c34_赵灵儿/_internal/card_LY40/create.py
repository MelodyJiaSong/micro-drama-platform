from pathlib import Path
import hashlib,os,json,sys,shutil,subprocess,re,time,concurrent.futures as cf,zipfile
from PIL import Image
w=Path(__file__).resolve().parent
c=w.parents[1];root=c.parents[4];os.chdir(root)
old=w.parent/'expressions_v16'
refs=c/'赵灵儿表情对照第十二轮'
dest=c/'赵灵儿人物卡_LY40与LY31'
web=c.parents[2]/'episodes/ep01/previews/arc_v4_cast/linger13'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rel(f):return f.relative_to(root).as_posix()
def save(f,obj):f.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
def read(f):return json.loads(f.read_text(encoding='utf8'))
chosen=['LY40','LY31']
proof={r['id']:r for r in read(old/'check.json')['images']}
pictures=[refs/(k+'.png') for k in chosen]
for p in pictures:assert sha(p)==proof[p.stem]['image']
angles={
'A01':('正面','头部和双肩完全转正正对镜头，左右耳坠均可见，瞳孔直视镜头，鼻尖在两瞳连线中垂线上。'),
'A02':('左转四十五度','脸和视线向画面左侧转四十五度，露出右侧面颊和耳朵，远侧的眼睛仍可见。'),
'A03':('右转四十五度','脸和视线明确地转向画面右侧四十五度，鼻尖朝画面右边，画面左边耳朵和耳坠完全露出，远侧的眼睛仍可见。'),
'A04':('左侧面','严格九十度正侧面像，鼻尖朝画面最左方，只有一只眼睛可见，另一眼完全被鼻梁遮挡。肩膀随脸转。'),
'A05':('右侧面','严格九十度正侧面像，鼻尖朝画面最右方，鼻子右边是空背景。画面左侧耳朵完整露出。只能见一只眼睛。肩膀随脸转。'),
'A06':('轻轻抬头','脸朝画面左方约二十度，轻轻抬头约十八度，下颌离开颈部，目光向上看，像在看树上的桃花。'),
'A07':('低头垂眸','脸朝画面右方约二十度，明确低头约二十五度，下巴收向颈部，视线落向手边，眼睛微微睁开，能看到头顶双髻与发缝。'),
'A08':('回眸','身体背向镜头转到三分之二背面，从肩膀上方轻轻回过头看镜头，露出清晰的四分之三脸，长发垂在背上，后背无盘扣。')}
moods={
'E03':('静听','安静地等对方说完。眉眼舒展，双唇放松自然轻合，嘴角持平，不带笑，温柔专注。'),
'E04':('好奇','像第一次听说岛外的趣事，单侧眉梢轻挑，双眼睁亮，视线往画面右侧，双唇微张，问出一句“真的？”'),
'E05':('顽皮','像刚想到了一个小把戏，目光偷瞟画面左方，轻轻抿嘴忍笑，单边嘴角翘起，眉梢轻扬，眼神狡黠。'),
'E06':('惊喜','忽然认出了熟人，眉心舒展，双眼一亮，向画面左上方望去。张口呼唤，露出小半排上齿，笑意从眼睛里溢出来。'),
'E07':('警觉','忽然听到背后动静，眼睛锐利地转向画面右侧，眉心轻轻收拢，嘴唇微张停住呼吸，带着一点戒备，笑意消失。'),
'E08':('忍泪','听到离别的话，水光含在下眼睑，眉头轻蹙，眼睛略向下看，嘴唇轻轻抿住。克制、动人，泪未落，无笑容，不哭喊。'),
'E09':('坚定','终于下定决心护住身后的人，眉梢压低，眼神正对镜头坚定清亮，唇线收紧，微收下巴，表情严肃，没有笑意。')}
body={'F01':('全身三视图','同一位真人演员同一套服装的全身定妆照，横幅3:2，一张图均匀并排三幅完整全身：最左完全正面朝向镜头，中间九十度侧面鼻尖向画面左方，最右完全背对镜头。统一站姿、头身比例和身高，双手自然垂放，三人互不重叠。发顶与双脚鞋底上下均有安全留白。上身和参考照片完全一致，蓝色短比甲止于腰，白色宽袖，腰系浅蓝细带垂下，接素白细褶长裙至脚踝，脚穿白色布鞋系浅蓝带。长发垂到腰，后背无盘扣。单色暖灰棚景无分隔线，无文字，无编号。')}
tasks=angles|moods|body
def run(k,v=1,extra=''):
 out=w/(k+('_r'+str(v)if v>1 else '')+'.png')
 f=out.with_suffix('.txt');log=out.with_suffix('.log')
 if out.exists()or log.exists():return
 prompt="""两张参考照片是同一位女子。第一张是她笑出声的样子，第二张是她闭唇浅笑的样子。只以这两张为依据拍摄同一个人的新定妆照，绝不能换人。最重要的是她清丽的五官和灵动的神韵，逐项对齐脸部比例、眼型眼距、眉毛、鼻尖鼻翼、唇峰、嘴角与下颌。变化只来自指定的姿态或表演，原有五官不做任何美化、磨皮或改妆。保留真实肤质。
"""
 if k in angles:prompt+='保持第二张图浅浅的闭唇微笑与面部肌肉状态，仅按要求改变姿态。'
 if k in moods:prompt+='与第二张参考完全相同的头部角度、肩膀位置、机位和人物大小，只改眼神与面部表情，像同一场戏紧接着的一帧。'
 prompt+=tasks[k][1]+extra+'\n'
 if k not in body:prompt+='与原图一致的单人竖幅2:3，发顶到腰带下方的景别，头顶完整留白，只有一张照片一个人，无拼图无文字。'
 prompt+='完全延续原片暖灰摄影棚、光线和造型，黑发半披长直发、双环髻各配一小簇白珠花和垂下的浅蓝飘带，水滴玉耳坠，白色交领宽袖，靛蓝暗花无袖短比甲浅蓝细边，正面三对浅蓝盘扣，白色腰间系浅蓝细绳，浅蓝蝴蝶结。'
 f.write_text(prompt,encoding='utf8')
 with log.open('x',encoding='utf8')as h:
  r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(f),'--ref',rel(pictures[0]),'--ref',rel(pictures[1])],stdout=h,stderr=subprocess.STDOUT)
 print(time.strftime('%H:%M:%S'),out.stem,r.returncode,out.exists(),flush=True)
if __name__=='__main__':
 save(w/'choice.json',dict(scope='赵灵儿人物卡审看',preference=[proof[k]for k in chosen],source='Ly40最好其次是LY31',application='就按这两个来，然后给我人物卡，我再看下所有角度和表情'))
 save(w/'brief.json',tasks)
 with cf.ThreadPoolExecutor(4)as pool:list(pool.map(run,sys.argv[1:]))
