from pathlib import Path
import os,sys,subprocess,time,json,hashlib,re,shutil,zipfile,concurrent.futures as cf
from PIL import Image
w=Path(__file__).resolve().parent
c=w.parents[1];root=c.parents[4];os.chdir(root)
old=w.parent/'expressions_v14'
refs=c/'赵灵儿表情对照第十轮'
dest=c/'赵灵儿表情对照第十一轮'
web=c.parents[2]/'episodes/ep01/previews/arc_v4_cast/linger11'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rel(f):return f.relative_to(root).as_posix()
def save(f,obj):f.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
def read(f):return json.loads(f.read_text(encoding='utf8'))
src=read(old/'check.json')['images']
brief=read(old/'brief.json')['brief']
def base(i):
 f=refs/f'LY{i-10}.png'
 assert sha(f)==src[i-21]['image']
 return f
def name(i):return f'LY{i}'
def run(i,v=1):
 key=name(i)+(f'_r{v}' if v>1 else '')
 out=w/(key+'.png');log=out.with_suffix('.log')
 if out.exists()or log.exists():return
 photo=base(i)
 prompt="""局部换装修图。只编辑这张照片的衣服、后发髻与头饰。将脸、耳朵和脖子当作完全保护的区域，尽量逐像素保留原照片的脸，包括发际线、鬓角碎发、眉眼形态、视线、鼻唇轮廓、唇缝、下颌和肤质。保持完全相同的表情、头的朝向、人物大小、肩膀姿势、机位、暖灰色摄影棚背景与光线。不要重画脸、磨皮、美颜或调整五官。
换成仙灵岛少女的经典蓝白古装。去掉横插玉簪和颈后低盘发，头顶两侧各一个小巧的黑发环髻，半披长直黑发自然垂在身后。两髻根部各有一小簇精巧的白色珠花，系纤长浅天蓝色丝带沿发后垂下。原有的水滴玉耳坠保持不变。保留白色宽袖交领内衫，浅蓝色细滚边，外穿靛蓝色细暗花织锦无袖短比甲，浅蓝镶边，胸前对襟三对浅蓝色小盘扣，腰间束浅蓝细绦。布料自然有质感。真人实拍，原照片竖幅2:3原景别不变。仅一人单张照片，无文字无拼贴。"""
 if i==27:prompt+='交领内衫为右衽，人物自身左襟压右襟。'
 if i==29:prompt+='严格保留原图侧背回头的身体角度，服装只呈现这个角度自然能看到的部分，背面没有盘扣。'
 if v>1:prompt+='请优先对齐原照双眼、鼻尖和嘴角的位置。'
 f=out.with_suffix('.txt');f.write_text(prompt,encoding='utf8')
 with log.open('x',encoding='utf8')as h:
  r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(f),'--ref',rel(photo)],stdout=h,stderr=subprocess.STDOUT)
 print(time.strftime('%H:%M:%S'),key,r.returncode,out.exists(),flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(run,map(int,sys.argv[1:])))
