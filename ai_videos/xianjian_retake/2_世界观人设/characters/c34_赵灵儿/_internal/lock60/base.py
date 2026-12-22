from pathlib import Path
import os,sys,subprocess,json,hashlib,shutil,time,collections,concurrent.futures as cf
from PIL import Image
w=Path(__file__).resolve().parent
c=w.parents[1];d=c.parents[2];root=d.parents[1];os.chdir(root)
ep=d/'episodes/ep01';p=ep/'previews';a=ep/'_internal/arc10_v4';src=w.parent/'expressions_v9/ZL60.png'
def read(f):return json.loads(Path(f).read_text(encoding='utf-8-sig'))
def rel(f):return Path(f).resolve().relative_to(root).as_posix()
def save(f,v):f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
def sha(f):
 with Path(f).open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def ff(*args):subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-filter_threads','1',*map(str,args)],check=True)
def board(n,v=4):return p/f'ep{n:02}_arc_v{v}'
def run(key,prompt,refs):
 dest=w/(key+'.png');log=dest.with_suffix('.log')
 if log.exists()or dest.exists():return
 txt=dest.with_suffix('.txt');txt.write_text(prompt,encoding='utf8')
 cmd=[sys.executable,'tools/codex_image.py','--out',rel(dest),'--prompt-file',rel(txt)]
 for ref in refs:
  assert Path(ref).exists(),ref
  cmd+=['--ref',rel(ref)]
 with log.open('x',encoding='utf8')as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 print(key,r.returncode,dest.exists(),flush=True)
def card(k):
 spec={'front':'严格正面站立，头和身体朝镜头，直视镜头，闭唇甜笑，双脚并齐朝镜头。','side':'严格左侧面九十度，鼻尖向画面左侧，头、躯干和双脚都朝左，双臂垂下，长发垂后。','back':'严格背面，背对相机，完全不露脸，垂下的长发自然分束，发带一左一右。'}[k]
 prompt='一张9:16竖幅中国古装电影全身定妆照。第一张四格图为唯一已定版的二十多岁成年女演员ZL60，精确复现图一左上角的眉眼、鼻、嘴、纤巧下巴、秀气鹅蛋脸和双髻白珠花淡蓝飘带，灵动、清澈俏丽。第二张只参考构图、身体姿态、戏服、布鞋、背景和比例，不能沿用第二张脸。'+spec+'服装按图二复原，白交领浅蓝滚边、纯白宽长袖，宝蓝暗纹长比甲盖过腰胯直至膝上，侧开衩，浅蓝细腰绳，白束脚长裤、蓝边白布鞋。发髻到脚底全入画，上下各留约6%空隙，纤细身形、双手空着自然下垂，素净暖灰摄影棚背景，柔光真实肌理。只出现一个人一张全身照，无文字无拼格无道具。'
 run(k,prompt,[src,c/'views'/(c.name+'_'+k+'.png')])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(card,['front','side','back']))
