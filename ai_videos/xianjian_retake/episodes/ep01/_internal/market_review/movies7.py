from finals6 import *
from release5 import compact5
import cv2
folders={1:'ep01_threshold_cut',0:'s1_threshold_cut',2:'ep02_market_cut'}
def directory(k):return ep/'previews'/folders[k]
def showmovies(keys):
 for path in [cc,nav]:
  doc=read(path);back6(w6,path)
  for k in keys:
   key={0:'s1',1:'s1-s6',2:'s7-s16'}[k]
   q=read(directory(k)/'preview.json')
   t=next((x for x in doc['sceneCuts'] if x['id']==key),None)
   if t is None:
    assert k==2
    t=dict(id=key,title=q['title'],part='ep02');doc['sceneCuts'].append(t)
   t['path']=rel(directory(k))
  compact5(path,doc)
def thumbnail(k,q,f):
 cap=cv2.VideoCapture(str(f));assert cap.isOpened()
 assert abs(cap.get(5)-24)<.01 and abs(cap.get(7)/24-q['duration'])<.046,(cap.get(5),cap.get(7),q['duration'])
 dest=directory(k);td=dest/'_internal/frames';td.mkdir(exist_ok=True,parents=True)
 for i in q['items']:
  frame=int(round(i['photoAt']*24));cap.set(1,frame);ok,img=cap.read();assert ok
  z=td/(i['shot']+'.webp');assert cv2.imwrite(str(z),cv2.resize(img,(512,288),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,89])
  i['image']=rel(z)
 cap.release()
 q.update(version=dest.name,video=rel(f),sha256=sha(f))
 save(dest/'preview.json',q)
 print('checked',k,len(q['items']),sha(f)[:14],flush=True)
def publish1():
 rec=read(w6/'screen.json');src=w6/'threshold.mp4'
 assert rec['movie']==sha(src)and rec['result']['conclusion'].strip('*').startswith('通过')
 fixes={'s1_st36':('婶婶低头','逍遥指着床脚辩解，婶婶低头看他。',51.875),'s4_st1':('客房窗边','窗棂和床帐之间，两名客人守着桌子。',None),'s4_st2':('空杯','青衣客面前放着一只白瓷杯。',None),'s4_st4':('催饭','蓝巾客坐在房内，扭头朝门口喊。',None),'s4_st11':('上菜','逍遥放下烧鸡，往桌上原有的白瓷杯里斟酒。',None),'s6_st8':('十里坡之约','老道约他明晚去十里坡，转身出了门。',None),'s6_st9':('院里没人','逍遥起身追到门边，望向院里的井台，哪里还有人影？',None),'s6_st10':('回味','背后是客栈大堂，逍遥还望着门外。',None)}
 for k,old in [(1,'ep01_gaze_cut'),(0,'s1_pulse_cut')]:
  d=directory(k);d.mkdir(exist_ok=True);movie=d/(folders[k]+'.mp4')
  q=read(ep/'previews'/old/'preview.json')
  if k:
   if not movie.exists():shutil.copy2(src,movie)
   assert sha(movie)==rec['movie']
  else:
   if not movie.exists():subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(src),'-map','0:v','-map','0:a','-map','0:s?','-t','129.833333','-c:v','libx264','-preset','veryfast','-crf','15','-c:a','copy','-c:s','mov_text','-movflags','+faststart',str(movie)],check=True)
  for i in q['items']:
   key=i['shot'] if k else 's1_'+i['shot']
   if key not in fixes:continue
   title,note,t=fixes[key];i.update(title=' · '.join(key.split('_')).replace('s','S',1)+' · '+title,note=note,detail=note)
   if t:i['photoAt']=t
  q['tagline']=('第 1 集' if k else '第一场')+' · Seedance 720p · 修订剪辑'
  q['notes']=[dict(title='本次改动',items=['床脚指完就切婶婶低头，密道留到稍后再揭晓。']+(['催饭留在房内，先交代桌上的空杯，再端来烧鸡和酒。','逍遥从门内追到门边，看见空院，再反打他的反应。']if k else []))]
  thumbnail(k,q,movie)
 showmovies([1,0])
if __name__=='__main__':publish1()
