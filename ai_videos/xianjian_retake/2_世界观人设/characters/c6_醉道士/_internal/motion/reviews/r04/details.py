from links import *
import csv,cv2 as cv,numpy as np,time,subprocess
cv.setNumThreads(1)
def C(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def img(p):return cv.imdecode(np.fromfile(p,dtype=np.uint8),1)
def combine(key, frames, stages):
 for j in range(0,len(frames),12):
  out=[]
  for f in frames[j:j+12]:
   a=np.hstack([stages[ver][f] for ver in range(2)])
   b=np.zeros((259,848,3),np.uint8);b[20:]=a;cv.putText(b,f'{key} U{f} {f/30:.3f}s',(10,15),cv.FONT_HERSHEY_SIMPLEX,.5,(93,213,251),1,cv.LINE_AA);out.append(b)
  while len(out)%2:out.append(np.zeros_like(b))
  cv.imencode('.jpg',np.vstack([np.hstack(out[j:j+2]) for j in range(0,len(out),2)]),[cv.IMWRITE_JPEG_QUALITY,94])[1].tofile(r/f'{key}_vid{j//12}.jpg')
samples={'k6002':[0,61,82,174,214,223,235,444,484,507,520,554,584,609,669,744,823,935,947,956,961,966,999,1061], 'k6003':[0,73,74,97,113,114,120,129,154,176,177,209,214,215,223,241,242,249,250,255,261,278,287,353], 'k6004':[0,50,84,85,88,124,180,220,288,333,384,420,456,490,512,540,561,592,610,634,648,649,672,707]}
notes=[]
for s,pk in zip(S,[520,250,288]):
 key=s.name[:5];t=m/'takes/r04_open7'/key;u=s/'ref/unity/v007';pcs=C(t/'pose.csv');cf=C(t/'contact.csv');sc=C(t/'swords.csv')
 cams={(x['cameraX'],x['cameraY'],x['cameraZ'],x['forwardX'],x['forwardY'],x['forwardZ'],x['fov']) for x in pcs}
 delta=cv.absdiff(img(t/'Side.png'),img(u/'Side.png'))
 print(key,'side changed',np.count_nonzero(delta),np.max(delta),np.mean(delta),'cams',cams,'swords', len(sc),[f['frame'] for f in sc[0:1]+sc[-1:]])
 if key=='k6002':
  print('blade tip peak',[(q['frame'],q['tipY']) for q in sc if int(q['frame']) in (520,669,823,961)])
  print('hip height/feet/palms at 520,961',[[q[x] for x in ['hipY','rFootY','lFootY','rPalmY','lPalmY']] for q in (pcs[520],pcs[961])])
  print('min margins',[(k,min((float(q[k]),q['frame']) for q in cf if q[k])) for k in ['coreMargin','headMargin','tableGap']])
 if key=='k6003':
  for anchor in ['groundR','groundL','spiderMargin','tipY']:
   a=[(float(q[anchor]),int(q['frame'])) for q in cf if q[anchor] and float(q[anchor])<=0]
   print(anchor,a[:1],min(a),a[-1:])
  print('palm sample',[(i,pcs[i]['rPalmY']) for i in [249,250,255,260,264]])
 if key=='k6004':
  print('z range',pcs[85]['hipZ'],pcs[648]['hipZ'],'step',[(i,np.round(np.linalg.norm([float(pcs[i]['rFoot'+ax])-float(pcs[i]['lFoot'+ax]) for ax in 'XYZ']),6)) for i in [85,288,648]])
 stages=[{},{}]
 for n,ver in enumerate(['color','white']):
  q=u/(ver+'.mp4')
  stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,duration,nb_frames','-of','json',str(q)]))['streams']
  cap=cv.VideoCapture(str(q),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
  ref=img(t/('Master.png' if n==0 else 'white.png'))
  k=0;delta=[];last=None;grey=[]
  while True:
   ok,frame=cap.read()
   if not ok:break
   if k==pk: peak_err=float(cv.absdiff(frame,ref).mean())
   small=cv.resize(frame,(424,239),interpolation=cv.INTER_AREA)
   mono=cv.cvtColor(small,cv.COLOR_BGR2GRAY)
   grey.append(mono.mean())
   if last is not None:delta.append(cv.absdiff(mono,last).mean())
   last=mono
   if k in samples[key]:stages[n][k]=small
   k+=1
  cap.release()
  assert k==len(pcs)
  data={'cue':key,'ver':ver,'stream':stream,'frames':k,'peak_mae':peak_err,'minLuma':min(grey),'static_count':int(np.sum(np.array(delta)==0)),'max_step':float(max(delta)),'max_at':int(np.argmax(delta))+1}
  print(data,flush=True);notes.append(data)
 combine(key,samples[key],stages)
(r/'dual.json').write_text(json.dumps(notes,indent=2),encoding='utf-8')
