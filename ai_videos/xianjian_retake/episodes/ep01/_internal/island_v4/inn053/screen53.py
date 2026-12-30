from base53 import *
from tools.preview_handoff import check
import cv2,numpy as np
from copy import deepcopy
from fractions import Fraction
import zipfile
from rush53 import scan
cv2.setNumThreads(2)
U=E/'previews/ep01_inn053_inputs'
O=E/'previews/ep01_inn053'
def thumbs(key):
 scan(key)
 return cv2.imread(str(W/key/'contact.jpg'))
def summary():
 for n in range(0,28,7):
  stack=[]
  for k in keys[n:n+7]:
   if not (W/k/'video.json').exists():continue
   x=thumbs(k)
   seq=[x[(j//5)*180:(j//5+1)*180,(j%5)*320:(j%5+1)*320]for j in [0,2,5,7,9]]
   y=np.hstack(seq)
   cv2.rectangle(y,(0,0),(61,29),(0,0,0),-1)
   cv2.putText(y,k,(5,21),0,.63,(255,255,255),1,cv2.LINE_AA);stack.append(y)
  if stack:cv2.imwrite(str(W/('row%d.jpg'%n)),np.vstack(stack),[1,93])
def dailies():
 assert sha(W/'ready.json')==sha(F)
 C.gate(E)
 q=read(U/'audio_preview.json')
 assert len(q['items'])==28
 fs=[];filt=[];total=0;chap={}
 for n,(k,g,b) in enumerate(zip(keys,q['seedance']['groups'],q['items'])):
  d=W/k;v=d/'original.mp4';meta=read(d/'video.json');rec=read(d/'receipt.json')
  assert sha(v)==meta['sha'] and meta['sid']==rec['submit_id'] and joined(g)==rec['prompt']
  assert g['inputs']==groups[n]['inputs']
  measured=read(d/'measured.json');assert measured['width']==1280 and measured['height']==720
  fs+=['-threads','2','-i',str(v)]
  sec=g['seconds']
  filt+=['[%d:v]fps=24,trim=end_frame=%d,setpts=PTS-STARTPTS,setsar=1[v%d]'%(n,sec*24,n),'[%d:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=end_sample=%d,asetpts=PTS-STARTPTS[a%d]'%(n,sec*48000,n)]
  chap.setdefault(b['chapter'],total)
  b.update(t=total,end=total+sec,photoAt=total+sec/2,badge=k+' · '+str(sec)+' 秒',subtitle='',note='完整拍摄素材，保留现场声和首尾余量。',referenceUse='review-only')
  total+=sec
 assert total==131
 filt+=[''.join('[v%d][a%d]'%(n,n)for n in range(len(keys)))+'concat=n=28:v=1:a=1[out][snd]']
 dest=W/'rushes.mp4'
 sp.run(['ffmpeg','-v','error','-y','-filter_complex_threads','4',*fs,'-filter_complex',';'.join(filt),'-map','[out]','-map','[snd]','-c:v','libx264','-preset','veryfast','-threads','10','-crf','14','-pix_fmt','yuv420p','-g','48','-c:a','aac','-b:a','256k','-movflags','+faststart',dest],check=True)
 assert not shot_take.media_problem(dest,total)
 h=sha(dest);o=O/'_internal'/h[:12];o.mkdir(exist_ok=True,parents=True)
 t=o/'rushes.mp4';shutil.copy2(dest,t)
 cap=cv2.VideoCapture(str(t));assert round(cap.get(7))==total*24
 pics=[]
 for k,b in zip(keys,q['items']):
  cap.set(1,int(b['photoAt']*24));ok,frame=cap.read();assert ok
  path=o/(k+'.jpg');cv2.imwrite(str(path),frame,[1,95]);b['image']=rel(path)
  f=cv2.resize(frame,(384,216),interpolation=cv2.INTER_AREA)
  cv2.rectangle(f,(0,0),(60,29),(0,0,0),-1)
  cv2.putText(f,k,(6,21),0,.63,(255,255,255),1,cv2.LINE_AA);pics.append(f)
 cap.release()
 cv2.imwrite(str(o/'overview.jpg'),np.vstack([np.hstack(pics[n:n+4])for n in range(0,28,4)]),[1,95])
 for x in q['chapters']:x['t']=chap[x['id']]
 q.update(title='第 1 集 · 酒剑仙补拍样片',tagline='28 条连看 · 2 分 11 秒 · 保留每条首尾余量和同期声，未剪入正片',video=rel(t),duration=total,sha256=h,editVersion=h[:12],links=[dict(label='对照原片机位与原声',href='/episode-preview?path='+rel(U)+'&audio=1'),dict(label='查看现有正片',href='/episode-preview?path='+rel(E/'previews/ep01_threshold_cut'))])
 for key in ('audio','source','cues'):q.pop(key,None)
 q['seedance']['cutSha256']=h
 print(check(q,spatial=True));save(O/'preview.json',q)
 print(rel(t),h[:12])
if __name__=='__main__':
 summary()
 if 'render'in sys.argv:dailies()
