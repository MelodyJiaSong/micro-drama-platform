from assets6 import *
import concurrent.futures as cf
folder=a/'plates';folder.mkdir(exist_ok=True)
base='为古装电影筹备拍摄一张中国江南场景实景勘景照。单幅照片，横幅16:9，完整出血，自然漫反射，低饱和柔和晨光，真实的材质肌理与尺度。不要任何文字、水印、相框、拼图或人影，绝不出现人或人脸，不要现代物件，不要游戏界面，不要插画及CG。'
plates={
'port':([place(23)],'以此水乡码头的实景为地理依据，退后半丈从石堤朝水边拍出两座独立伸向水面的栈桥，近处小竹篷渔船，远处绸货帆船，垂柳低拂，江湾与对岸层山原来坡向，晨雾很薄。'),
'gate':([place(14),place(25)],'同一座余杭两层木客栈正门的斜侧实景照。从院内的石井方向望向正门，清楚看见关节完整的一道及地门槛，两根深木圆柱，门扉敞开。门内有一小段柜台，门外是晒着晨光的石板和一个低矮的无靠背旧木凳。'),
'shore':([place(60)],'从同一处小码头向岛上斜拍，镜头在空的小舢板内，船头棕绳在前景，石滩旁边是原图短木栈桥，山岩青苔与蕨类密生。空气中淡淡的薄雾，一条小径上坡通往绿荫，真山真水。'),
'woods':([place(61)],'同一片湿润海岛森林，靠近小路右边一人合抱的老树，沾露的板根和苔石占前景，轻微侧逆光。保留图中小路转折、柔和光束与海平线，远处有淡淡的白雾。只拍环境，不要动物、精灵。'),
'guanyin':([place(74),place(62)],'取图一同一尊白石观音雕像，一比一保留手势、面容、衣褶和莲台，低机位从一片厚实浮叶上仰拍。周围是图二的清澈大湖、低石桩和巨大厚实的荷叶迷宫。山中晨雾。没有房屋。'),
'dao':([obj(17)],'电影兵器道具棚拍正投影图，完全按照参考中那把木柄单刃实用佩刀，窄铜护手、长直刀身、只在刀尖微上扬、刃长五个柄长。刀柄在画左，刀尖在右。下方平行放置与刃同长的一支原色深棕木鞘。整刀与鞘均不裁切，水平完整。只陈列这两件东西，平整灰麻布背景，无桌凳、铜钱等其他物件，无任何人。')}
def render(item):
 key,(refs,s)=item;f=folder/(key+'.png');pr=f.with_suffix('.txt');log=f.with_suffix('.log')
 if f.exists()or log.exists():return
 pr.write_text((base if key in plates else '古装真人电影16:9画幅一张剧照，35mm电影胶片细节。低饱和清晨自然光，古代中国江南，真实材料，物理尺度准确。无字无水印，单一画幅，无拼图，不要CG感或游戏感。')+s,'utf8')
 args=[sys.executable,'tools/codex_image.py','--out',rel(f),'--prompt-file',rel(pr)]
 for path in refs:
  assert path.exists(),path
  args+=['--ref',rel(path)]
 with log.open('xb')as z:r=subprocess.run(args,cwd=root,stdout=z,stderr=subprocess.STDOUT)
 print(key,r.returncode,f.exists(),flush=True)
def batch(dic):
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(render,dic.items()))
if __name__=='__main__':batch(plates)
