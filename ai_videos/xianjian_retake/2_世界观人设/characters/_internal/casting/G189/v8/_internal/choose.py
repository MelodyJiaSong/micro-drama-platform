from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,hashlib,datetime,subprocess,json,threading,time,shutil,re
p=Path(__file__).resolve().parent;v=p.parent;casting=v.parent;chars=casting.parents[2];show=chars.parent.parent;root=show.parents[1]
og=casting/'v5/Z75.png';ref=p/'reference.jpg'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rel(f):return f.relative_to(root).as_posix()
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def save(f,obj):f.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def ff(*args):subprocess.run(['ffmpeg','-v','error','-nostdin','-threads','2','-filter_threads','2','-y',*map(str,args)],cwd=root,check=True)
designs=[
('初见梨涡','小巧心形脸，颧骨柔和向内，鹅蛋般的额头，短而收尖的下巴，明亮杏核眼，眉尾细长。听见有人叫自己，刚要答应，嘴唇分开露一线白牙，右颊有浅梨涡。'),
('偷听风声','纤长的古典瓜子脸，眼距稍宽，外眼角微微下垂的清澈鹿眼，眉峰低缓，鼻尖小巧。头轻偏三度，像第一次听到远方的笛音，嘴角正要翘起，眼睛带着好奇。'),
('雨后雀跃','饱满额角和纤秀下巴的窄心形脸，圆润的杏眼内眼角尖，眼尾轻扬，眉毛颜色略深，山根挺，笑时左颊有浅浅酒窝。被逗笑了，明快地露出小小的门牙，眉梢抬起。'),
('莲叶藏笑','清瘦的椭圆脸，脸颊收得自然，削薄的下颌线，下巴小巧有尖，双眼皮浅，眼裂略长向上舒展，秀丽的挺鼻，弓形唇峰。像藏着小秘密，刚忍住笑，眸光明亮，唇角自然含住。'),
('灵犀一点','短中庭的小瓜子脸，额头稍宽，清秀低弧眉配乌亮的大杏眼；鼻梁细直，嘴唇微厚，下巴小而尖。下巴轻抬，像是突然猜中了谜底，双眸一亮，绽开真诚轻快的笑。'),
('溪边初雪','修长秀丽的鹅蛋脸，侧颊窄、下颌末端自然尖，宽双眼皮，纤长睫毛，眉形清淡舒展，鼻头秀气。眉心放松，说出一个轻轻的“咦”字前嘴唇刚打开，眼神天真又专注。'),
('春水笑眼','紧凑的桃心小脸，略高的苹果肌，脸颊下缘短而窄，明显的美人尖，柳叶眉，明亮饱满的眼睛笑起来弯成新月。看见熟人来访，先是眼睛笑，再温柔地露齿一笑，双颊有细小笑窝。'),
('落花回眸','窄长的菱形美人脸，颧弓清秀，下颌斜线柔和，明媚的扇形双眼皮，眉眼间距略大，浅浅的花瓣唇，鼻梁高秀。微侧五度回眼看镜头，一缕细发随风掠过耳边，好奇而喜悦。'),
('小鹿问路','上宽下窄的细巧瓜子脸，软弧眉，大眼，眼尾下弯一点点，秀气挺鼻，唇角天生略翘。眉梢微微一抬，像是带着一点恳切地等人回答，眸光清澈，有轻轻的笑。'),
('晴光扑面','轮廓分明、窄而流畅的古典心形脸，饱满额头，低眉骨，清亮深黑瞳仁，桃瓣一样的大杏眼和高挺秀鼻，下巴柔和收尖。忽然见到最喜欢的花开了，惊喜地看向镜头，开朗的笑容刚刚露出上排牙。')]
common='''为真人古装仙侠电影选女主角。拍一张独立的4:5竖幅真人摄影正面试妆照。参考图是上一位虚构演员的试妆，仅用于统一造型、镜头、布景和柔和逆光。现在换另一位五官比例和脸部骨相明显不同的中国成年女演员，20至22岁，天生惊艳动人的东方古典美。气质纯净端正、天真烂漫，像个是在仙岛长大、对外面世界充满善意和惊喜的女孩。灵气要靠真实眼神和细腻自然的小表情表现。特别要做到：'''
style='''
黑发自然分缝，纤细碎发，左右两个秀气发髻，几朵小白珠花与淡蓝色轻纱飘带，两束长发落在胸前。白交领浅蓝细滚边，外层宝蓝暗花长比甲延伸到腰以下，与原图相同。身形纤秀，脸型小巧清瘦，下巴收窄而不僵硬，大眼睛，高鼻梁。目光清澈坦荡，瞳孔里有水面反射的细亮天光，柔和粉润的唇，脸上淡淡自然红晕，清透原生皮肤可见细小绒毛与肌理，像抓拍的活人，避免厚妆、网红滤镜、塑料皮肤、夸张美瞳、挑逗或邪气。平视85毫米镜头，发顶留出一线空间至胸口，双肩入镜，双眼都能看清。仙灵岛湖边，青翠垂柳和白莲花在远处虚化，薄雾中的蓝色远山，柔和的晨光。画面只有一位演员，手在画外，干净无文字、水印、边框与拼图。'''
lock=threading.Lock()
def make(i):
 code='Z'+str(i+91);out=v/(code+'.png');f=p/(code+'.txt');log=p/(code+'.log')
 if out.exists()or log.exists():return
 f.write_text(common+designs[i][1]+style,encoding='utf8')
 with lock:time.sleep(1.8)
 with log.open('xb')as r:rc=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--ref',rel(ref),'--prompt-file',rel(f)],cwd=root,stdout=r,stderr=subprocess.STDOUT).returncode
 print(code,rc,out.exists(),flush=True)
if __name__=='__main__':
 assert sha(og).startswith('5f1712852f8b2af6')and (root/'tools/codex_image.py').exists()
 if not ref.exists():ff('-i',og,'-vf','scale=840:-2','-q:v',2,ref)
 with ThreadPoolExecutor(8)as service:list(service.map(make,range(10)))

