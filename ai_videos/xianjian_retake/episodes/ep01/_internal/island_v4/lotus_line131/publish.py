from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_line131'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take130'
B=E/'previews/ep03_lotus_lab130'
C=E/'previews/ep03_lotus_take131'; J=E/'previews/ep03_lotus_lab131'; t=read(T/'preview.json');b=read(B/'preview.json')
import numpy as np
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)
import shutil,cv2
def put(p,q):
 q.parent.mkdir(exist_ok=True,parents=True)
 if not q.exists():shutil.copyfile(p,q)
 assert sha(p)==sha(q)
def url(p,ver):return '/episode-preview?path='+p.as_posix()+'&v='+ver
def save(f,obj):
 blob=json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode('utf8')
 assert len(blob)<1048576 and json.loads(blob)==obj
 tmp=f.with_suffix('.new131');tmp.write_bytes(blob);tmp.replace(f)
bc=copy.deepcopy(b);tc=copy.deepcopy(t)
beat={'s34_st14':('褐叶一蹿','后脚刚踩实，铜褐叶突然一蹿。他身子一晃，张开双臂稳住重心。'),
      's34_st15':('回望石台','他回头看向渐远的八角台，目光跟着台沿移动。')}
for data in [bc,tc]:
 for y in data['items']:
  if y['key'] not in beat: continue
  title,dt=beat[y['key']]
  y.update(title=y['title'].rsplit(' · ',1)[0]+' · '+title,detail=dt)
  if data is tc:y['note']=dt
for i in [16,17]:
 g=bc['seedance']['groups'][i];dest=J/'_internal'/g['id'];dest.mkdir(parents=True,exist_ok=True)
 y=bc['items'][i];s=g['shots'][0]
 assert s['item']==i+1 and y['key']==s['staging']['key']
 g['title']=y['title']
 g['inputs']=[x for x in g['inputs']if x['kind']!='audio']
 for r in g['inputs']:
  p=Path(r['path']);q=dest/'upload'/p.name;put(p,q);r['path']=q.as_posix()
 g['prefix']=g['prefix'].replace('，声音@音频1','')
 s['text']=s['staging']['positions']+'。'+y['detail']+('左脚最后离开石台，八角台留在身后。' if i==16 else '双脚留在同一条叶脉上，水纹向后退。')
 g['suffix']='全程无对白，不做说话口型。仅保留水声、衣料响动和自然呼吸。画面无字幕或水印，不生成配乐。'
 f=dest/'prompt.txt';f.write_bytes(('\n'.join([g['prefix'],s['text'],g['suffix']])).encode('utf8'))
 g.update(promptPath=f.as_posix(),promptSha256=sha(f))
 assert '音频' not in str(g) and '哎哟'not in str(g)
for i in [0,1,19]:
 assert bc['seedance']['groups'][i]==b['seedance']['groups'][i]
dg=sha(U/'cut.mp4');v=C/('film_'+dg[:12]+'.mp4')
put(U/'cut.mp4',v)
reviews=J/'review.mp4';paired=J/'paired.mp4'
put(U/'review.mp4',reviews);put(U/'paired.mp4',paired)
bc.update(title='第 3 集 · 荷叶水阵 · 乘叶过水',tagline='80 镜预演 · 褐叶离台后只保留一句对白',video=reviews.as_posix(),sha256=sha(reviews),editVersion=sha(reviews)[:12])
bc['seedance']['cutSha256']=bc['sha256']
bc['pairedPreview']=dict(path=paired.as_posix(),sha256=sha(paired),cutSha256=bc['sha256'])
for link in bc['navigation']:link['href']=link['href'].replace(url(B,b['editVersion']),url(J,bc['editVersion']))
assert all(x not in str(bc)for x in ['哎哟','我没动','收刀出林'])
save(J/'preview.json',bc)
tc.update(title='第 3 集 · 荷叶水阵 · 一格白光',tagline='Seedance 2.5 · 720p · 76 镜 · 出林与乘叶修订版',video=v.as_posix(),sha256=dg,editVersion=dg[:12])
tc['seedance']['cutSha256']=dg
tc['seedance']['groups'][7]['title']='踏叶、回望与低头确认'
tc['navigation']=[dict(label='乘叶段新拍摄指令',href=url(J,bc['editVersion'])+'&view=seedance&scene=s34&shot=st15'),dict(label='对照上一版',href=url(T,t['editVersion']))]
tc['notes'][0]['items'][-1]='出林直切池面。乘上褐叶后只保留「这荷叶自己会动！」。资料模式展示当时提交的原始指令，包含已从剪辑中删去的动作和对白。'
for i,k in [(16,862),(17,900)]:
 tc['items'][i]['end']=tc['items'][i+1]['t']=k/24
loc=C/'_internal'/dg[:12];loc.mkdir(parents=True,exist_ok=True)
cap=cv2.VideoCapture(str(v))
for ix in [16,17,18]:
 x=tc['items'][ix];f=round((x['end']+x['t'])*12)
 p=loc/f"still{ix+1:03}.jpg";cap.set(1,f);ok,frame=cap.read();assert ok
 assert cv2.imwrite(str(p),frame,[cv2.IMWRITE_JPEG_QUALITY,93]);x['image']=p.as_posix()
cap.release()
assert tc['items'][16]['key']=='s34_st15' and tc['items'][18]['key']=='s34_st17'
assert len(tc['items'])==76 and all(a['end']==z['t'] for a,z in zip(tc['items'],tc['items'][1:]))
assert not any(x in str(tc['items'])for x in ['我没动','哎哟','收刀出林'])
assert not any(x['key']=='s33_st17' for x in tc['items'])
for orig,g in zip(t['seedance']['groups'],tc['seedance']['groups']):
 assert g['inputs']==orig['inputs'] and g['promptSha256']==orig['promptSha256']==sha(g['promptPath'])
 assert '\n'.join([g['prefix'],*[s['text']for s in g['shots']],g['suffix']]).encode()==Path(g['promptPath']).read_bytes()
save(C/'preview.json',tc)
links={k:'http://127.0.0.1:8766'+url(f,d['editVersion']) for k,f,d in [('film',C,tc),('pending',J,bc)]}
write(U/'urls.json',links);print(links,flush=True)