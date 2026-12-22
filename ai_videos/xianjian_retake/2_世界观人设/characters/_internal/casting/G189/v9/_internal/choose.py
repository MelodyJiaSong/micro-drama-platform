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
('清水芙蓉','正面看镜头，刘亦菲经典的流畅鹅蛋轮廓，骨相舒展，纤细双眼皮，大而修长的眼睛，鼻头带一点点向下的弧度，闭唇浅笑。'),
('风动双鬓','纤长脸型，额头微饱满，小小美人尖，眉色稍浅，眼尾上扬，鼻梁弧度明显，视线回到镜头，含蓄微笑，风拂鬓角。'),
('偷乐','窄心形下颌，鼻头小，饱满的卧蚕，柳眉杏眼，头略向左倾，忍不住笑出一排上牙，眉梢舒展，露出甜美的笑眼。'),
('听水','小巧的长鹅蛋脸，柔和的高颧骨、下巴秀气，精致鼻梁和低眉弓，右转约十五度，微微张唇，像在认真听水声。'),
('初晴','纤细瓜子脸，眉眼乌黑，眉尾略长，挺秀的高鼻梁，五官更集中，抬头看向光里，好像忽然发现有人来，露齿轻笑。'),
('莲心','前额稍宽，侧颊较窄，眉毛舒展，细长的双眼皮睫毛自然，唇线小而清晰。保持正脸，抬眼看人时刚泛起一点笑意。'),
('一声应答','窄菱形小脸，颧弓清秀，略短中庭，清晰的眉峰，明亮杏眼。转向镜头五度，眉梢略抬，轻启双唇准备回答。'),
('山雾','修长清秀的鹅蛋脸，面中稍长，眼间距略宽，山根高，眼尾细长上挑，微微侧脸，唇角轻舒，淡淡笑意。'),
('小欢喜','上宽下窄，短而尖秀的下颌，卧蚕略深，眼形更饱满，两颊微红，正面看过来，绽开眉眼弯弯的开朗大笑。'),
('初见','额角偏窄，侧面轮廓柔和，浅扇形双眼皮，略宽眉间，鼻尖灵秀。正视轻轻歪头，唇角上扬，真诚又有一点害羞。')]
common='''为赵灵儿这个角色拍一张单独的4:5竖幅真人试妆剧照。人物长相请明显贴近中国女演员刘亦菲（Liu Yifei，Crystal Liu）成年二十出头的古典气质和面部特征。重点是刘亦菲有辨识度的眉骨、清澈凤眼，内眼角尖，眼尾修长略上扬，清秀鼻骨带自然起伏，高而柔和的颅顶，饱满额头和流畅纤秀的下颌。脸型必须和原参考图的模特有明显不同。附件仅供双髻、服装和背景照明参照。面部重新选角，整体清透干净、温柔灵动、天真可爱，自然如抓拍。本版特征：'''
style='''
黑发自然分缝，纤细碎发，左右两个秀气发髻，几朵小白珠花与淡蓝色轻纱飘带，两束长发落在胸前。白交领浅蓝细滚边，外层宝蓝暗花长比甲延伸到腰以下，与原图相同。身形纤秀，脸型小巧清瘦，下巴收窄而不僵硬，大眼睛，高鼻梁。目光清澈坦荡，瞳孔里有水面反射的细亮天光，柔和粉润的唇，脸上淡淡自然红晕，清透原生皮肤可见细小绒毛与肌理，像抓拍的活人，避免厚妆、网红滤镜、塑料皮肤、夸张美瞳、挑逗或邪气。平视85毫米镜头，发顶留出一线空间至胸口，双肩入镜，双眼都能看清。仙灵岛湖边，青翠垂柳和白莲花在远处虚化，薄雾中的蓝色远山，柔和的晨光。画面只有一位演员，手在画外，干净无文字、水印、边框与拼图。'''
lock=threading.Lock()
def make(i):
 code='ZF'+str(i+1);out=v/(code+'.png');f=p/(code+'.txt');log=p/(code+'.log')
 if out.exists()or log.exists():return
 f.write_text(common+designs[i][1]+style,encoding='utf8')
 with lock:time.sleep(1.8)
 with log.open('xb')as r:rc=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--ref',rel(ref),'--prompt-file',rel(f)],cwd=root,stdout=r,stderr=subprocess.STDOUT).returncode
 print(code,rc,out.exists(),flush=True)
if __name__=='__main__':
 assert sha(og).startswith('5f1712852f8b2af6')and (root/'tools/codex_image.py').exists()
 if not ref.exists():ff('-i',og,'-vf','scale=840:-2','-q:v',2,ref)
 with ThreadPoolExecutor(8)as service:list(service.map(make,range(10)))

