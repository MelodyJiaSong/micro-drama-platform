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
('露水','偏刘亦菲。修长鹅蛋脸，颧弓极顺，眉眼舒展，带上张柏芝式黑亮的杏眼和清晰的浓眉毛流。正面，闭唇有一点温柔的笑。'),
('清溪','约三成张柏芝。脸型偏窄，额角柔和，眼尾长而清丽，眉峰明显，鼻梁立体，细巧的唇峰。脸侧约十度，视线温柔回到镜头。'),
('小梨涡','刘亦菲的柔美额头和秀挺鼻梁，张柏芝的精致小脸、短下庭和笑时明亮的眼睛。窄心形脸，下巴秀尖。头轻歪，露出一线门牙，脸颊浮起浅酒窝。'),
('初遇','刘亦菲清澈舒展的凤眼，张柏芝俏丽的美人尖、浓眉、挺直鼻梁和纤细收紧的下颌。小巧瓜子脸，正面眉梢轻抬，轻启唇，像是心头有一个问号。'),
('春光','两人特质各半。上半脸有张柏芝标志性的长浓眉、深睫与明眸，鼻唇和鹅蛋脸偏刘亦菲，纤巧下巴，微微仰头迎光，愉快露齿笑。'),
('月下','两人特质各半。刘亦菲式柔和眉弓和眼尾，张柏芝式清晰直挺鼻骨，透亮灵动的黑眼睛，秀美而清晰的下颌，略长的菱形脸，正脸抿唇微笑。'),
('花影','张柏芝的立体眉骨和双眼皮，略宽的上庭，细尖下巴和小美人尖，刘亦菲古典的眼尾和舒展神情，身子略转，回脸浅笑，略带羞意。'),
('喜上眉梢','偏张柏芝，经典港风浓眉，明亮深邃的杏仁眼，吸睛的精致心形脸，清晰的颧骨转折。保留刘亦菲温柔气质，笑得眼尾弯起，露出小小的白牙。'),
('涟漪','七成张柏芝，纤秀长眉，双眸有深度，鼻梁高挑小巧，清瘦流畅的鹅蛋脸。刘亦菲的清澈眼神和柔美唇形。听见一声轻唤，好奇地微微侧头，微张唇。'),
('晴空','偏张柏芝。清秀标致的窄瓜子脸，颊线利落，乌黑的浓眉和清亮的大眼睛，高挺有骨感的鼻梁。刘亦菲式额头和眼角，正面望向镜头，笑容清甜明朗。')]
common='''一张独立的4:5竖版中国古装仙侠片试妆剧照，赵灵儿。女演员是一个全新的成年东方美人，二十二岁，面部骨相融合张柏芝(Cecilia Cheung)与刘亦菲(Crystal Liu)两位成年女演员在二十多岁时的优点。取张柏芝港片里神采飞扬的漂亮眉眼、精致立体的鼻梁与灵动神情，兼具刘亦菲的自然古典仙气、清秀温柔和纯真。融为一张真实独特的脸，比例协调，天真烂漫、清澈可爱，端正，目光充满善意。附件只用于蓝白服装、双髻、自然光与湖面背景。换一位新演员的脸，五官和脸型必须不同。单人半身照，具体长相：'''
style='''
黑发自然分缝，纤细碎发，左右两个秀气发髻，几朵小白珠花与淡蓝色轻纱飘带，两束长发落在胸前。白交领浅蓝细滚边，外层宝蓝暗花长比甲延伸到腰以下，与原图相同。身形纤秀，脸型小巧清瘦，下巴收窄而不僵硬，大眼睛，高鼻梁。目光清澈坦荡，瞳孔里有水面反射的细亮天光，柔和粉润的唇，脸上淡淡自然红晕，清透原生皮肤可见细小绒毛与肌理，像抓拍的活人，避免厚妆、网红滤镜、塑料皮肤、夸张美瞳、挑逗或邪气。平视85毫米镜头，发顶留出一线空间至胸口，双肩入镜，双眼都能看清。仙灵岛湖边，青翠垂柳和白莲花在远处虚化，薄雾中的蓝色远山，柔和的晨光。画面只有一位演员，手在画外，干净无文字、水印、边框与拼图。'''
lock=threading.Lock()
def make(i):
 code='ZB'+str(i+1);out=v/(code+'.png');f=p/(code+'.txt');log=p/(code+'.log')
 if out.exists()or log.exists():return
 f.write_text(common+designs[i][1]+style,encoding='utf8')
 with lock:time.sleep(1.8)
 with log.open('xb')as r:rc=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--ref',rel(ref),'--prompt-file',rel(f)],cwd=root,stdout=r,stderr=subprocess.STDOUT).returncode
 print(code,rc,out.exists(),flush=True)
if __name__=='__main__':
 assert sha(og).startswith('5f1712852f8b2af6')and (root/'tools/codex_image.py').exists()
 if not ref.exists():ff('-i',og,'-vf','scale=840:-2','-q:v',2,ref)
 with ThreadPoolExecutor(8)as service:list(service.map(make,range(10)))

