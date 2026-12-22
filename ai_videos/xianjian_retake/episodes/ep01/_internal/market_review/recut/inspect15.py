from route14 import *
from common_s import MediaClient,invoke,RequestLog,stamp
import time
prior=out;out=rd/'final15';out.mkdir(exist_ok=True);raw=out/'raw';raw.mkdir(exist_ok=True)
stage=rd/'finish';keys=read(stage/'keys.json');script=read(stage/'timeline.json')
original=read(prior/'edit.json');start=original['split']
def ledger(i):return read((stage if i==4 else rd/'r15')/'ledger'/(keys[i]+'.json'))
def norm(i):
 x=ledger(i)
 assert x['status']=='stored' and x['sha']==sha(x['path'])
 z=next(c for c in probe(x['path'])if c['codec_type']=='video')
 assert z['width']==1280 and z['height']==720
 f=raw/(str(i)+'_'+x['sha'][:10]+'.mp4')
 if not f.exists():
  temp=f.with_suffix('.part.mp4')
  ff('-threads',4,'-i',x['path'],'-map','0:v:0','-map','0:a:0','-filter_threads',2,'-vf','fps=24,scale=1280:720:flags=lanczos:out_color_matrix=bt709,setsar=1,format=yuv420p','-af','aresample=48000:async=1:first_pts=0','-c:v','libx264','-crf',12,'-preset','veryfast','-threads',5,'-g',24,'-video_track_timescale',24000,'-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709','-c:a','aac','-b:a','300k',temp);temp.replace(f)
 check=probe(f);n=int(check[0]['nb_frames']);a=dec(x['path']);assert abs(n/24-len(a)/48000)<.3
 print(i,len(a)/48000,n,z['avg_frame_rate'],z.get('color_space'),loud(a),flush=True)
 sf.write(raw/f'{i}.wav',a,48000,subtype='FLOAT')
 ix=[2]+list(range(10,n-5,12))+[n-3];pairs=[(k,'%d  %.2f'%(k,k/24))for k in ix];th=take(f,ix)
 for h in range(0,len(ix),36):sheet('raw15_%d_%d'%(i,h),th,pairs[h:h+36],6,230)
 # Estimate cuts for review, no model or automatic edits.
 cap=cv2.VideoCapture(str(f));prev=None;dif=[]
 for j in range(n):
  ret,frame=cap.read();assert ret
  d=cv2.resize(frame,(68,38),interpolation=cv2.INTER_AREA).astype('float32')
  if prev is not None:dif.append([float(np.abs(d-prev).mean()),j])
  prev=d
 cap.release()
 mark=[(j,round(d)) for d,j in dif if d>16]
 save(raw/f'{i}.json',dict(key=keys[i],source=x['path'],source_sha=x['sha'],norm=rel(f),frames=n,fps=24,marks=mark))
 print(i,'cuts',mark[:25],flush=True)
def transcribe():
 tag='dialog_'+sha(raw/'layout.json')[:10];source=raw/(tag+'.mp3');target=raw/(tag+'.json');ticket=raw/(tag+'_request.json')
 if not ticket.exists():
  ff('-i',raw/'listen.wav','-vn','-ar','16000','-ac','1','-b:a','80k',source)
  args=['transcribe','--audio',str(source),'--out',str(target),'--authorization','用户已确认第二集出片及剪辑，核对五条新镜头原声、口型时间点及是否缺字。']
  save(ticket,dict(input=sha(source),at=stamp()))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(source),target=rel(target)),lambda:MediaClient().provider_cli('creation',args))
 d=read(target);assert d['http_status']==200 and sha(source)==d['source_sha256']==read(ticket)['input']
 doc=d['actual_transcription'];w=doc['words']
 for i,z in enumerate(read(raw/'layout.json')):
  t=z['start'];batch=[dict(r,start=round(r['start']-t,3),end=round(r['end']-t,3))for r in w if t<=(r['start']+r['end'])/2<t+z['duration']+.55]
  save(raw/f'words{i}.json',batch)
  print('ASR',i,''.join(('%g'%r['start'])+r['text'] for r in batch if r['text'].strip()),flush=True)
def combined():
 waves=[];t=0;layout=[]
 for i in range(5):
  m=read(raw/f'{i}.json');a=sf.read(raw/f'{i}.wav',dtype='float32')[0]
  waves.extend([a,np.zeros((48000,2),dtype='float32')]);layout.append(dict(start=t/48000,duration=len(a)/48000,sha=m['source_sha']));t+=len(a)+48000
 sf.write(raw/'listen.wav',np.concatenate(waves),48000,subtype='PCM_24');save(raw/'layout.json',layout);transcribe()
if __name__=='__main__':
 todo=set(range(5))
 while todo:
  for i in sorted(todo):
   if not((stage if i==4 else rd/'r15')/'ledger'/(keys[i]+'.json')).exists():continue
   row=ledger(i)
   if row['status']=='stored':
    if not(raw/f'{i}.json').exists():norm(i)
    todo.remove(i)
   if row['status']in ('check','failed'):print('check',i,row.get('error',row.get('reason')),flush=True);sys.exit(2)
  if todo:time.sleep(8)
 combined()
