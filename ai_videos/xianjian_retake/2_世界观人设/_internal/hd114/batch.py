from pathlib import Path
import json,sys,subprocess as sp,concurrent.futures as cf,threading,time,hashlib
from PIL import Image
w=Path(__file__).resolve().parent.relative_to(Path.cwd())
owner=w.parents[2]
reg=json.loads((owner/'_internal/asset_registry.json').read_bytes())
db={a['id']:a for a in reg['assets']}
views=dict(front='正向，人眼高度，交代主体和周围关系，35mm中广角',reverse='反向。摄影师移动到主体的另一头，回望原机位所在的一侧，180度反打。展示原先相机背后的空间，严禁镜像或重复正向构图',side='侧向。摄影师绕主体移动九十度，用正侧面展现纵深，前中后景分离',wide='广角全局。退至空间边缘稍高的视点，用18毫米超广角完整交代整个场所、全部出入口、远近层次与通行关系。和正向机位有明显区别',plan='俯视全局。正上方向下垂直摄影，画面上北下南，真实大场景，室内采用片场移开顶棚从天花板向下拍，完整可见地面走道及固定布置，不画平面图')
hints={'yuhang':'江南余杭河边二层木构客栈，黛瓦旧白墙、褐木梁柱，平民旅店而非豪华宫殿。南门进入一楼大堂，西侧长柜台酒瓮，东侧八仙桌条凳青瓷杯，北墙木楼梯接二楼，二楼沿挑空大堂的回廊通客房，格扇窗透入柔和晨光。','shuiyue':'南方仙岛上的水月宫，灰青瓦、白粉墙、沉香色木柱、青石庭院，细腻湿润空气，清雅克制。','lotus':'薄雾碧水长满莲叶，一道窄青石长平桥，方石栏柱，桥口两侧对称的两尊莲座石像，尽头是水月宫青瓦白墙门洞。','island':'中国江南仙岛，淡青色水面，石砌岛沿，薄雾透天光，疏落桃树斑驳，散落桃花瓣。','maze':'江南山水中广袤莲池，大小莲叶高低错落，八角阵台和石柱标出蜿蜒水路。','port':'宋代江南余杭临河市集，青石河堤、木结构平房、灰瓦白墙和细竹篷。'}
hints['willow']='近岸有一块低矮圆润苔石搭着蓝白衣物，旁边是更高的老树桩。面对池心时树桩在左、衣石在右。石岸大池北侧桃林中另有一口小池。只见衣物。'
pairs=[(i,c) for i,z in reg['buildings'].items() for c in z['cameras']]
first=['hall','loft','willow','inn','palace','stonepair','bed','kitchen','west','middle','lower','annex','sickbed']
pairs.sort(key=lambda p:(p[1] not in first,first.index(p[1]) if p[1] in first else 100,'after' in p[0]))
def prompt(i,c,v):
 level=reg['buildings'][i];s=level['site'];e=reg['environments'][c];env=e if e['instance']==i else e['variants'][i]
 return ('独幅横向16:9高清环境照片，目标1920×1080或更高清，真人古装电影实地勘景，实景搭建全尺寸。'
 +level['title']+'。'+hints.get(s,'中国古代江南，自然旧化的真实材质。')+hints.get(c,'')+'本张主体只拍摄「'+env['title'].replace('李逍遥','')+'」。状态为'+level['state']+'。'
 + '。'.join(env['anchors'][-4:] if s not in ('island','yuhang','shuiyue','maze','lotus') else [])+
 '。本张唯一机位要求为'+views[v]+'。'+('参考图为同一地点的实景正向照片，保持建筑、道具、光线及世界方位连续，必须真正更换机位。' if v!='front' else '')+
 '自然光，真实镜头，物理可信材质、自然磨损和尺度，丰富细节，避免饱和过度。空景，无人物无肉身，无文字标记无拼贴，拒绝微缩模型、玩具、CG渲染感、游戏截图及插画。')
queue=[dict(instance=i,card=c,view=v,prompt=prompt(i,c,v)) for i,c in pairs for v in views]
(w/'plan.json').write_text(json.dumps(queue,ensure_ascii=False,indent=1),'utf8')
stop=threading.Event()
def gen(i,c,v):
 if stop.is_set():return False
 path=w/i/c/(v+'.png');path.parent.mkdir(exist_ok=True,parents=True)
 log=path.with_suffix('.log')
 if path.exists() or log.exists() or (i,c,v)==('island','willow','front'):return path.exists()
 with log.open('xb') as fp:
  args=[sys.executable,'tools/codex_image.py','--out',path.as_posix(),'--prompt',prompt(i,c,v)]
  if v!='front':args+=['--ref',(path.parent/'front.png').as_posix()]
  print('start',i,c,v,flush=True)
  ret=sp.run(args,stdout=fp,stderr=sp.STDOUT)
 if ret.returncode or not path.is_file():
  print('halt',i,c,v,flush=True);stop.set();return False
 with Image.open(path) as im:
  print('done',i,c,v,im.size,flush=True)
  if im.width<1280 or im.height<720 or im.width<=im.height:stop.set();return False
 return True
if __name__=='__main__':
 with cf.ThreadPoolExecutor(max_workers=4) as pool:
  for x in sys.argv[1:]:
   i,c,v=x.split('/');pool.submit(gen,i,c,v)

