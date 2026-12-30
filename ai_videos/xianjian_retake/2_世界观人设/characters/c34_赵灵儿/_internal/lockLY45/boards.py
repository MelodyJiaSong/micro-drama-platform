from common34 import *
from PIL import Image
import concurrent.futures as cf
w=work;p=ep/'previews';prev=w.parent/'lock75'
groups=read(prev/'groups.json')
chosen=sum(groups,[])+[471]
rows=read(w.parent/'lock60/rows.json')
assert sha(src)==next(r['image']for r in read(w.parent/'front_profile_v1/check.json')['photos'] if r['id']=='LY45')
def get(i):return w/'frames'/f'ly45_{i}.png'
def before(i):return prev/'frames'/f'z75_{i}.png'
def old(n):return p/f'ep{n:02}_arc_v6'
def new(n):return p/f'ep{n:02}_arc_v7'
def make(key,s,refs):
 file=w/(key+'.png');log=file.with_suffix('.log')
 if log.exists() or file.exists():return
 prompt=file.with_suffix('.txt');txt(prompt,s)
 with log.open('x',encoding='utf8')as f:
  r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(file),'--prompt-file',rel(prompt)]+sum([['--ref',rel(q)]for q in refs],[]),stdout=f,stderr=subprocess.STDOUT,cwd=root)
 print(ts(),key,r.returncode,file.exists(),flush=True)
def grid(fs,g):
 if g.exists():return
 g.parent.mkdir(exist_ok=True,parents=True)
 assert len(fs)==4
 args=sum([['-i',f]for f in fs],[])
 chain=';'.join(f'[{i}:v]scale=896:504,setsar=1[a{i}]'for i in range(4))+';[a0][a1][a2][a3]xstack=inputs=4:layout=0_0|896_0|0_504|896_504[out]'
 ff(*args,'-filter_complex_threads','1','-filter_complex',chain,'-map','[out]','-frames:v',1,g)
look='''必须严格采用第一张白珠花三视照中同一位成年女子的真人五官，正面和左右正侧面是同一个人，眼型眼距、眉峰、鼻尖鼻翼、唇峰与下颌逐一对齐。不要复制三联图格式。中分乌黑半披双环髻，白珠花配浅蓝色细长飘带，水滴玉耳坠，白色交领宽袖，靛蓝暗花短比甲三对浅蓝盘扣，配浅蓝细腰绦系于前方，白色长裙，白布鞋系浅蓝带。自然真实的皮肤质感，清丽，灵动，表演自然。'''
prompt='''请局部编辑第二张所附的四格电影分镜照片。输出必须保持第二张原有的横幅16:9、严格等分2行2列、中线无缝拼接的四幅电影画面，分格原位保留，格子间无空隙无边框、无文字。第一张仅用作女主角本人的正脸与侧脸定妆参考。''' + look + '''
唯一改动是将第二张中蓝白衣装、双髻飘带的年轻女子赵灵儿替换成第一张定妆三视图中的女子，按原镜头复现她的姿势、视线、表情与发丝光。保留第二张每格原有的人数、男女站位、景别、摄影角度、环境、动态、光影、色调、天气。严禁改变其他人物面孔和服装，老人、男子、孩子和其他女子保持原样。只出现背影、局部或过肩时照原格保留背影与遮挡，不能转头露正脸。没有她的画格原样保留。不要新加人物或其他物件。'''
def draw(j):
 k=f'b{j:02}';g=w/'layout'/(k+'.png')
 grid([before(i)for i in groups[j]],g)
 make(k,prompt,[src,g])
def costume():
 make('full','第一张为定版面容，第二张为衣装、动作与构图模板。仅修改第二张正面和侧面的面部特征与发饰。'+look+'原样保留第二张的全身正面、全身正侧面朝左、全身背面三人并排位置，正脸为自然轻浅闭唇笑。头顶、鞋底完整，全身等高，双臂垂在身侧。禁止添加其他小图。横版3:2、纯暖灰背景，无文字。',[src,li/'赵灵儿人物卡_LY40与LY31/F01.png'])
def hero():
 make('portrait','''由这张同一位女子的真人定妆三联照拍摄一张正面半身定妆肖像。仅左边第一格的正脸，严格保留原照的眼睛大小、眼距、略翘的小巧鼻尖、嘴型和下巴，微微闭唇笑，真实的肤质，暖灰摄影棚。'''+look+'竖幅2:3，只输出一位人物，发顶至腰带下方完整留白，正面直视镜头，双肩端正，绝不拼图，无文字。',[src])
def run(k):
 if k=='full':costume()
 elif k=='portrait':hero()
 else:draw(int(k))
if __name__=='__main__':
 save(w/'groups.json',groups)
 with cf.ThreadPoolExecutor(6)as pool:list(pool.map(run,sys.argv[1:]or ['full','portrait']+list(range(len(groups)))))

