from base import *
W=Z;bid=trial;folder=que;review=record;q=p2;rows=p2['rows'];target=N/'preview.json'
log=RequestLog(target)
def receipts():
 result={}
 for j,r in enumerate(rows):
  n=r['group'];p=folder/f'{j}.json'
  if (folder/f'{j}.recovery.json').exists():p=folder/f'{j}.recovery.json'
  if not p.is_file():continue
  try:k=read(p)
  except Exception:continue
  assert k['request_id']==str(uuid.uuid5(uuid.UUID(bid),n))
  result[n]=k
 return result
def status():
 a=receipts();accepted={k:v for k,v in a.items()if 'receipt'in v}
 stopped={k:v for k,v in a.items() if 'stopped'in v}
 assert len(set(x['receipt']['submit_id']for x in accepted.values()))==len(accepted)
 stages={}
 for k,v in accepted.items():
  temp=W/k/'status.json'
  stages[k]='downloaded' if (W/k/'video.json').is_file()else read(temp)['state'] if temp.is_file()else v['receipt'].get('gen_status')or 'submitted'
 stats=dict(at=utc(),batch=bid,accepted=len(accepted),left=len(rows)-len(a),stopped=stopped,states=dict(Counter(stages.values())),byid=stages,creditsInReceipts=sum(v['receipt'].get('credit_count')or 0 for v in accepted.values() if isinstance(v['receipt'].get('credit_count'),(int,float))))
 return stats

import cv2,numpy as np
cv2.setNumThreads(1)
endstates={'fail','failed','canceled','cancelled','transfer_error'}
def analyze(k,p):
 v=p/'original.mp4';cap=cv2.VideoCapture(str(v));images=[];energy=[];slices=[];last=None
 fps=cap.get(5);sample=int(cap.get(7));assert fps>0 and sample>12
 show=set(np.linspace(1,sample-2,12).round().astype(int));j=0
 while True:
  ok,img=cap.read()
  if not ok:break
  tiny=cv2.resize(img,(128,72),interpolation=cv2.INTER_AREA)
  diff=float(cv2.absdiff(tiny,last).mean())if j else 0;last=tiny
  energy.append([round(diff,2),round(float(tiny.mean()),2),round(float(tiny.std()),2)])
  if j in show:
   a=cv2.resize(img,(324,182),interpolation=cv2.INTER_AREA)
   cv2.rectangle(a,(0,0),(102,19),(8,14,22),-1)
   cv2.putText(a,k+' '+str(j),(3,14),0,.47,(241,242,243),1,cv2.LINE_AA)
   images.append(a)
  j+=1
 cap.release();assert len(images)==12 and sample==j
 assert cv2.imwrite(str(p/'sheet.jpg'),np.vstack([np.hstack(images[u:u+4])for u in range(0,12,4)]))
 streams=read_probe(v);video,= [x for x in streams if x['codec_type']=='video']
 assert [video['width'],video['height']]==[1280,720]
 write(p/'qc.json',dict(video=sha(v),frames=sample,fps=fps,audio=any(s['codec_type']=='audio'for s in streams),stats=energy,abrupt=[z for z,row in enumerate(energy)if row[0]>31],black=[z for z,row in enumerate(energy) if row[1]<10 or row[2]<3]))
 return sample
def read_probe(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration,sample_rate,channels,start_time,nb_frames','-of','json',str(p)]))['streams']
def receive(k,row,stamp):
 p=W/k;p.mkdir(exist_ok=True);rec=stamp['receipt'];sid=rec['submit_id']
 if (p/'video.json').exists():
  assert read(p/'video.json')['sid']==sid
  return
 if not (p/'receipt.json').exists():write(p/'receipt.json',stamp)
 assert read(p/'receipt.json')['receipt']['submit_id']==sid
 state=read(p/'status.json')if (p/'status.json').exists()else {}
 if state.get('state')in endstates or state.get('next',0)>time.time():return
 data=shot_take.query(E.resolve(),sid,None)
 st=data.get('gen_status')or 'unknown'
 reason=str(data.get('fail_reason','')or data.get('error',''))[:270]
 s=dict(at=utc(),sid=sid,state=st,reason=reason,attempt=state.get('attempt',0)+1,est=data.get('estimated_remaining_seconds'),next=time.time()+max(45,min(180,(data.get('estimated_remaining_seconds')or 60)*.7))if isinstance(data.get('estimated_remaining_seconds'),(int,float))else time.time()+72)
 if st=='unparsed':s.update(message=str(data.get('raw',''))[:160])
 write(p/'status.json',s)
 if st=='success'and video_url(data):
  v=p/'original.mp4'
  if not v.exists():
   fails=state.get('downloads',0)
   if fails>=3:
    s.update(state='transfer_error');write(p/'status.json',s);return
   tmp=p/f'partial{fails+1}.mp4'
   s.update(downloads=fails+1);write(p/'status.json',s)
   log.download('dreamina',video_url(data),tmp,timeout=145,attempt=fails+1)
   issue=shot_take.media_problem(tmp,row['seconds'])
   if issue:raise ValueError(issue[:150])
   tmp.replace(v)
  n=analyze(k,p)
  write(p/'video.json',dict(sid=sid,at=utc(),sha=sha(v),frames=n,seconds=row['seconds'],prompt=hashlib.sha256(row['prompt'].encode()).hexdigest(),streams=read_probe(v)))
def watch():
 limit=time.time()+int(sys.argv[1] if len(sys.argv)>1 else 9000)
 previous=None
 while time.time()<limit:
  a=receipts()
  for row in rows:
   k=row['group']
   if 'receipt'not in a.get(k,{}):continue
   try:receive(k,row,a[k])
   except Exception as exc:
    write(W/k/'exception.json',dict(at=utc(),kind=type(exc).__name__,message=str(exc)[:260]))
    print('exception',k,type(exc).__name__,flush=True)
  st=status()
  write(W/'progress.json',st)
  key=(st['accepted'],st['states'],st['stopped'])
  if key!=previous:
   print(utc()[11:19],key,flush=True);previous=key
  if (st['stopped'] or st['accepted']==len(rows)) and set(st['states']).issubset({'downloaded'}|endstates):return
  if 'once'in sys.argv:return
  time.sleep(12)
if __name__=='__main__':watch()


