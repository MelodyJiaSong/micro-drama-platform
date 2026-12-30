import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OPENCV_FFMPEG_THREADS']='1'
from pathlib import Path
from PIL import Image,ImageDraw
import cv2,numpy as np,time,json,hashlib,sys,subprocess,csv
cv2.setNumThreads(1)
r=Path(__file__).resolve().parent
m=r.parents[1];c=m.parents[1];op=m/'takes/r05_open7'
dirs=[next((c/'skills').glob('k600%d_*'%i)) for i in (5,6,7)]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def tiles(name,seq,w,h,ncol=2):
 im=Image.new('RGB',(ncol*w,((len(seq)+ncol-1)//ncol)*(h+18)),(12,12,14))
 draw=ImageDraw.Draw(im)
 for j,(label,p) in enumerate(seq):
  pic=(Image.open(p).convert('RGB') if isinstance(p,Path) else p.copy())
  pic.thumbnail((w,h),Image.Resampling.LANCZOS)
  x=j%ncol*w;y=j//ncol*(h+18)
  im.paste(pic,(x+(w-pic.width)//2,y+(h-pic.height)//2))
  draw.text((x+4,y+h),label,fill=(253,253,255))
 im.save(r/(name+'.jpg'),quality=92)
def rgb(p):return np.array(Image.open(p).convert('RGB'),dtype='int16')
def diff(a,b):
 diff=np.abs(a-b)
 return [int(diff.max()),round(float(diff.mean()),6),int((diff>6).sum())]
def inspect():
 out={}
 ref=c/'_internal/J43_selected'
 tiles('model',[(n,ref/(n+'.png')) for n in ('identity','J43_views')],716,550)
 for i,d in enumerate(dirs,5):
  tag='k600'+str(i)
  v=d/'ref/unity/v007';src=m/'takes/v007'/tag;chk=op/tag
  doc=d/(d.name+'.md')
  main=d/(d.name+('_peak_v1.png' if i==5 else '_peak_v5.png'))
  films=['v01/phases','v01/close']+{5:['v02/angle','v01/reverse','v04/second'],6:['v05/shift'],7:['v02/angle']}[i]
  filmfiles=[('U'+str({5:136,6:78,7:122}[i])+' peak',main)]+[(n,d/'ref/film'/(n+'.png')) for n in films]
  obs=sorted((d/'ref/observed/v02').glob('*.png'))
  if i==6:obs.append(d/'ref/G36_trial.png')
  if i==5:tiles('film5',filmfiles,700,426)
  else:tiles('film'+str(i),filmfiles,715,500)
  tiles('ev'+str(i),[(p.name,p) for p in obs],1090,560,1)
  names='Master white Front Side Back ThreeQuarter Top Detail Contact bare core'.split()
  tiles('cams'+str(i),[('r05_open7 '+n,chk/(n+'.png')) for n in names]+[('published analysis',v/'analysis.png')],512,288,3)
  paths=[doc,main,v/'color.mp4',v/'white.mp4',c/'motion/v007/C6Motion_J43_v007.zip',*obs,*[n[1] for n in filmfiles[1:]],chk/'pose.csv',chk/'probe.txt',chk/'contact.csv',chk/'screen.csv',src/'color.csv',src/'white.csv',*[v/(n+'.png') for n in names]]
  record={'sha':{p.relative_to(c).as_posix():sha(p) for p in paths}}
  record['camera_diff_max_mae_channels_gt6']={n:diff(rgb(chk/(n+'.png')),rgb(v/(n+'.png'))) for n in names}
  record['csv_agree']=all(sha(chk/'pose.csv')==sha(src/(name+'.csv')) for name in ('pose','color','white'))
  record['match_mp4']=all(sha(v/(name+'.mp4'))==sha(src/(name+'.mp4')) for name in ('color','white'))
  print(i,list(record['sha'].values())[:5],record['csv_agree'],record['match_mp4'],{k:v for k,v in record['camera_diff_max_mae_channels_gt6'].items() if v[0]},flush=True)
  nums={5:[0,55,104,136,166,195,210,239,257],6:[0,32,51,78,91,112,129,163,191],7:[0,42,82,96,122,139,157,184,215]}[i]
  images={}
  for kind in ['color','white']:
   p=v/(kind+'.mp4')
   stream=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_entries','stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames,duration','-of','json',str(p)]))['streams']
   cap=cv2.VideoCapture(str(p),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
   N=0;prev=None;delta=[];means=[]
   while True:
    ok,im=cap.read()
    if not ok:break
    if N in nums:images[N,kind]=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB))
    if prev is not None:delta.append(round(float(cv2.mean(cv2.absdiff(im,prev))[1]),6))
    means.append(round(float(cv2.mean(im)[1]),4))
    prev=im
    N+=1
   cap.release()
   record[kind]=dict(stream=stream,decoded=N,meanG_bounds=[min(means),max(means)],deltaG=delta,peak_vs_unity=diff(np.array(images[nums[{5:3,6:3,7:4}[i]],kind]),rgb(chk/('white.png' if kind=='white' else 'Master.png'))))
   print(i,kind,stream,N,record[kind]['meanG_bounds'],delta.count(0),max(delta),record[kind]['peak_vs_unity'],flush=True)
  tiles('pair'+str(i),[(f'{kind} U{n}',images[n,kind]) for group in (nums[:3],nums[3:6],nums[6:]) for kind in ('color','white') for n in group],450,253,3)
  out[tag]=record
  (r/'r05metrics.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':inspect()
