from common48 import *
from PIL import Image
import threading
allrows=read(ward/'inventory.json')
sel=read(ward/'visible.json')
custom={
184:'画面左侧从门口探进来的青年。只改他，右方的中年女掌柜完全不动。',
196:'井旁右侧站着的青年。妇人、木桶、摇把和井都不动。',
206:'画面中部回头望的扎马尾青年。保持逆光和前景虚焦妇人的遮挡。',
209:'左边的米色衣服青年。他旁边的蓝衣姑娘完全不改。',212:'左边看向孩子的青年。保持孩子的样貌、衣饰、姿态完全不变。',221:'左边坐着的青年。右边老人完全不变。',227:'画面右侧的青年，左边蓝衣姑娘完全不变。',231:'画面右侧回头的男子，不动蓝衣女子。',
244:'右边回头的青年，左侧女子不变。',254:'画面左侧的青年，不动右侧摊主。',260:'左边的青年，不动旁边的妇人。',273:'右边垂首的青年，不动左边摊主。',
283:'左边弯腰的青年，不动右边戴斗笠的船夫。',294:'右边米色衣服青年，不动左边深衣中年人。',305:'右边的青年，不动左边的中年男子。',332:'右边的青年，不改左边褐衣孩子。',358:'正对画面的年轻伙计。画面左侧的黑衣人不动。',
374:'画面左侧米衣青年，右侧戴头巾的船夫完全不动。',385:'前额擦伤、沾土的位置不变，眼神紧盯画外。',394:'长剑挥出去时的侧脸。保留剑刃与剑尖全部长度和方向。',450:'雨夜有淋湿的碎发。肤色仍受冷色天光影响，不能变成白天。',465:'侧脸闭眼的状态不变，不能睁眼。',477:'左侧米衣青年，蓝衣女子和桌案完全不改。',482:'画面最左侧的青年，不动两位女性。',483:'左侧青年，保持面向右侧，两位角色的相对高度不变。',484:'左边青年，不动右边蓝衣女子。',485:'画面主体是米衣青年，不动右侧局部遮挡。',497:'中央前倾的米衣青年，不动右前景。',510:'只拍到嘴角和下巴的局部。保持遮挡，镜头不后退，不补画眼睛或全脸。',518:'左侧前倾的青年，蓝衣姑娘完全不变。',520:'左边的米衣青年，不动右侧蓝衣姑娘。',526:'左前方沉思的青年，不动右方女子。',536:'双手抱拳的青年。只改脸，不动手指。',544:'画面左侧的青年，保留侧脸。右边蓝衣女子的脸完全不改。',557:'远处的男青年，背景女子位置不变。'}
def inventory():
 mapping={};tasks=[]
 for i in sel:
  r=allrows[i-1];assert i==r['code']
  f=root/r['src'];digest=sha(f)
  if digest not in mapping:
   h=copy.deepcopy(r);h.update(old=digest,out=rel(ward/'images'/(r['key']+'.png')),keys=[])
   tasks.append(h);mapping[digest]=h
  mapping[digest]['keys'].append(i)
 save(ward/'jobs.json',tasks)
 return tasks
def instruction(t):
 i=t['code'];sid=t['sid']
 which=custom.get(i,'原画中唯一一位穿浅米麻短衫、束高马尾的成年男青年。')
 keep='如果本来搭着伙计的白巾，就在完全相同的位置保留，原来没搭就不要加。'
 if sid>=31:keep+='保留在岛上经历过的水汽、汗、泥尘、衣衫破损、法术光和暗部反光。绝不改变武器、护具与动作。'
 return f"""横幅16:9，真人古装电影分镜的局部选角修订。第一张为要修改的镜头，第二张是已经选好的虚构青年演员X48本人的定妆照片。严格以图一为画布，只把其中一位男演员改成图二的演员。目标是{which}
锁定图一的镜头、人物在图中的大小、景别和边缘裁切、身体重心、头的朝向、头发运动、视线与表情，保持嘴唇开合的程度。绝不照搬图二的笑容、正面角度、姿势、背景和光线。保持第一张画面里的戏剧情绪与表演状态。背向、侧脸、低头或闭眼都不允许转向观众。画面不加任何人。
请仔细对照图二的脸部骨相和五官比例，重现图二这位二十二岁中国男演员。俊秀的心形脸、眉眼舒展、亮润杏眼、挺秀鼻梁、颊边浅梨涡、柔和收窄的下颌，无胡须，高扎黑马尾、米白色窄发带。肩背比旧男演员稍宽而结实，修长有力，有游泳运动员的自然肩腰比例。保留原图米麻交领短衫、窄赭棕里领、白袖、哑黑布护腹和护腕。{keep}
其他演员和环境保持图一原样，包括所有手、道具、衣层、空间位置、建筑、布景和虚实关系。完全匹配图一明暗、光向、色温、曝光、胶片颗粒和焦距。保持图一横版16:9全画幅，不得出现文字水印拼图和标记。只出一张。"""
def make(t,version=''):
 f=root/t['src'];out=root/t['out']
 if version: out=ward/'redo'/(t['key']+version+'.png')
 q=ward/'prompts'/(out.stem+'.txt');log=ward/'logs'/(out.stem+'.log')
 for d in (q.parent,log.parent,out.parent):d.mkdir(exist_ok=True,parents=True)
 if out.is_file():return 'exists'
 if log.exists():return 'check'
 assert sha(f)==t['old']and sha(src)=='6e88e009faef0214161041c24a75430355efa3677afc8af2b1e11080cf845e31'
 if not q.is_file():txt(q,instruction(t))
 with log.open('xb')as r:
  c=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(q),'--ref',rel(f),'--ref',rel(src)],cwd=root,stdout=r,stderr=subprocess.STDOUT)
 state='error'
 if c.returncode==0 and out.is_file():
  with Image.open(out)as pic:
   w,h=pic.size;pic.verify()
   if 1.67<w/h<1.86 and w>1100:state='ok'
   else:state=f'format:{w}/{h}'
 print(ts(),t['code'],t['key'],state,flush=True);return state
if __name__=='__main__':
 tasks=inventory()
 if sys.argv[1]=='run':
  pick=[int(i)for i in sys.argv[3:]]
  wanted=tasks if not pick else [next(t for t in tasks if t['code']==i)for i in pick]
  with ThreadPoolExecutor(int(sys.argv[2]))as pool:print(collections.Counter(pool.map(make,wanted)),flush=True)

