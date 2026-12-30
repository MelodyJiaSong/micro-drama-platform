from base import *
import numpy as np,cv2
source=(H/'raster.py').read_text('utf-8-sig').split('def replace_frame')[0]
frag=(F/'atmosphere.glsl').read_text('utf-8-sig')
vert=(H/'main.vert').read_text().replace('out vec3 p;', 'out vec3 localpos; flat out int kind;out vec3 p;').replace('a=ms[i*2];','localpos=pos;kind=int(ms[i*2+1].w / 10.);a=ms[i*2];').replace('b=ms[i*2+1];','b=ms[i*2+1];b.w-=10.*kind;')
source=source.replace("(H/'main.vert').read_text()","vert").replace('M=ctx.buffer(mats.tobytes())','''
for ii,name in enumerate(names):
 if name.startswith("叶面"):mats[ii,7]+=20
 if name.startswith(('石匾基','洞天匾','石刻字')):mats[ii,7]+=50
M=ctx.buffer(mats.tobytes())''')
source=source.replace('H=Path(__file__).parent;', 'H=Path(__file__).parent.parent/"lotus_pass125";').replace("(H/'main.frag').read_text()","frag").replace('w,h=960,540','w,h=1920,1080').replace('480,270','960,540').replace('1536,1536','3072,3072').replace('final.clear(.724,.833,.862)','final.clear(.59,.674,.691)').replace('pass1(vao,pr,vp,geo)','')
import types
r=types.ModuleType('r');r.vert=vert;r.frag=frag;r.__file__=__file__
exec(source,r.__dict__)
pool=read(F/'pool.json')
tex={}
for i,(slot,name) in enumerate(dict(rock='a7c33',water='b2096',canopy='cd7fd',woods='8720a',pink='366ef',still='2mazepost',stones='27df0').items(),3):
 img=cv2.imdecode(np.fromfile(pool[name],np.uint8),cv2.IMREAD_COLOR)
 tex[slot]=r.ctx.texture((img.shape[1],img.shape[0]),3,img[:,:,::-1].copy().tobytes());tex[slot].build_mipmaps();tex[slot].use(i);r.pr[slot]=i
roots=np.arange(len(r.names))
for _ in range(22):roots=np.where(r.parent[roots]>=0,r.parent[roots],roots)
skip=('少年','还刀','锤头','锤柄','飞沫','回波','锤首','木屑','铜箍','五符','莲子','残甲','武士','落叶痕','旧日客栈','白玉像主控','裂柄','崩石','碎甲','碎片','虬枝','冠.','灌木','桃枝','冠','桃花','脉.','支脉','露.','滴水','阵纹','卦','机关','菱花','方章','桥纹','铜线','阳刻')
mask=np.array([not r.names[x].startswith(skip) and not r.names[j].startswith(skip) for j,x in enumerate(roots)])
mask &= np.array([int(r.mats[j,3]) in (0,1,4,13,14) or n.startswith('叶面') for j,n in enumerate(r.names)])
mask&=np.array([not n.startswith(('蕊','花药','莲心','花蕊','珠','柱线','籽','符箱','箱盖')) for n in r.names])
mask &= roots!=774
mask |= np.array([n.startswith(('白玉八角地台','石柱·藏符','压顶','柱箍','石匾基','洞天匾','石刻字')) for n in r.names])
r.film &=mask;r.dry &=mask & (r.mats[:,3]!=4)
out=F/'angles';out.mkdir(exist_ok=True)
cams=read(P/'_internal/calibration.json')['shots']
views={}
def draw(j,row,f):
 r.samples[f].update({k:row[k] for k in ('eye','target','lens')})
 r.pr['j'].value=float(row.get('index',12))
 data=r.draw(f)[:,:r.w]
 data=cv2.resize(data,(1280,720),interpolation=cv2.INTER_AREA)
 # Depth-of-field approximation in plate render, retain silhouettes, no overlay.
 if j!='wide':
  i=row['index']
  soft=1.25 if i in (3,4,5,10,11,12,15,17,18,20,21,27,33,34,50,51,52,68,69,70,71,72,73,74,75,76) else 2.45
  data=cv2.GaussianBlur(data,(0,0),soft)
 file=out/(j+'.png')
 assert cv2.imwrite(str(file),data,[cv2.IMWRITE_PNG_COMPRESSION,2])
 views[j]=str(file)
for c in cams:
 if 'partial' in sys.argv and c['index'] not in (3,34,36,77,79):views[c['camera']]=str(out/(c['camera']+'.png'));continue
 draw(c['camera'],c,c['view']['fr'])
 if len(views)%10==0:print(len(views),flush=True)
draw('wide',dict(eye=[-34,-73,107],target=[0,9,0],lens=27),cams[4]['view']['fr'])
sheet([(k[4:],v)for k,v in views.items()],'render',8,168)
dump(F/'angles.json',views)

