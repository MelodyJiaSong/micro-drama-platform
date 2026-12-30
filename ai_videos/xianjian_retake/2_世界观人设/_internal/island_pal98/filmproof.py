"""保留已授权本地试剪的画面对照，只取环境帧，不做镜头关联。"""
from survey import *
from fractions import Fraction
import cv2,numpy as np
cv2.setNumThreads(1)
froot=root/'film';out=froot/'frames'
selected={
 'ep03_landfall':{0:'船至浅滩',26:'林间路径',48:'水上石阵',134:'浮叶之上',142:'彼岸',162:'桃林',175:'树桩',184:'入宫方向',185:'临水桥道',186:'望向宫门',187:'旧版入口',190:'清泉室接戏',202:'室内药架'},
 'ep04_promise09':{0:'殿内供奉',14:'侧室烛影',26:'榻前陈设'},
 'ep06_story_v5':{9:'池畔桩',26:'重返山门',36:'药物位置'}}
def local(q):return q.resolve().relative_to(Path.cwd()).as_posix()
def pointer(q):return dict(path=local(q),sha256=sha(q))
def render():
 out.mkdir(exist_ok=True)
 table={}
 for key,seq in selected.items():
  m=json.loads((froot/(key+'.json')).read_bytes());source=Path(m['source'])
  assert source.is_file()and sha(source)==m['sha256']
  cmd=['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate,nb_frames,width,height','-of','json',str(source)]
  probe=json.loads(subprocess.check_output(cmd))['streams'][0]
  clip=cv2.VideoCapture(str(source));assert clip.isOpened()
  print(key,len(m['samples']),probe,flush=True)
  for i,name in seq.items():
   f=int(m['samples'][i]['frame'])
   assert 0<=f<int(probe['nb_frames'])
   clip.set(cv2.CAP_PROP_POS_FRAMES,f)
   ok,img=clip.read()
   assert ok and int(clip.get(cv2.CAP_PROP_POS_FRAMES))==f+1
   dest=out/f'{key}_{i:03}.jpg'
   jpeg=cv2.imencode('.jpg',img,[int(cv2.IMWRITE_JPEG_QUALITY),97])[1]
   if not dest.exists():dest.write_bytes(bytes(jpeg))
   reread=cv2.imdecode(np.frombuffer(dest.read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR)
   mae=float(cv2.absdiff(img,reread).mean())
   assert mae<5.5
   image=pointer(dest)
   alignment=dest.with_suffix('.json')
   dump(alignment,dict(image=image,source=dict(path=local(source),sha256=m['sha256']),probe=probe,matches=[dict(tile=1,frame=f,sec=f/float(Fraction(probe['r_frame_rate'])),mae=mae)]))
   table[key[2:4]+'_'+str(i)]=dict(title=name+' · 试剪 '+key[2:4]+' · 帧 '+str(f),**image,alignment=pointer(alignment))
   dump(out/'index.json',table)
  clip.release()
if __name__=='__main__':render()
