from send import *
from difflib import SequenceMatcher
from concurrent.futures import ThreadPoolExecutor
import time,re
out=I/'qc';out.mkdir(exist_ok=True)
def jobs3():
 for ph in ['drama','battle','last','rescue','retry']:
  d=I/ph
  if not(d/'timeline.json').exists():continue
  for k,item in read(d/'timeline.json').items():
   p=d/'ledger'/(k+'.json')
   if not p.exists():continue
   a=read(p)
   if a['status']=='stored':yield (k,a,item)
def norm(s):return re.sub('[^一-龥]','',s.replace('10','十').replace('6','六').replace('5','五').replace('1','一'))
def inspect3(row):
 k,a,item=row;f=root/a['path'];assert sha(f)==a['sha']
 d=out/k;d.mkdir(exist_ok=True)
 if (d/'state.json').exists() and read(d/'state.json')['sha']==a['sha']:return
 data=dict(sha=a['sha'],key=k,path=rel(f),duration=item['seconds'],expected=item['lines'],ok=None)
 key='audio_'+a['sha'][:10]
 src=d/(key+'.mp3');ticket=d/(key+'.ticket.json');dest=d/(key+'.json')
 if not (d/'strip.jpg').exists():
  run(['ffmpeg','-loglevel','error','-threads','3','-y','-i',f,'-vf','fps=8/'+str(item['seconds'])+',scale=208:116,tile=4x2','-frames:v','1','-q:v','2',d/'strip.jpg'])
 if item['lines']:
  if not ticket.exists():
   run(['ffmpeg','-loglevel','error','-y','-i',f,'-vn','-ar','16000','-ac','1','-b:a','64k',src])
   args=['transcribe','--audio',str(src),'--out',str(dest),'--authorization','第三集已获出片授权，核对本组实际台词、起止和剪辑余量。']
   save(ticket,dict(original=sha(f),source=sha(src),at=stamp()))
   try:invoke('creation transcribe',dict(argv=args,original=rel(f),source=RequestLog.file(src),target=rel(dest)),lambda:MediaClient().provider_cli('creation',args))
   except Exception as err:print(k,'asr_error',str(err)[:99],flush=True)
  if dest.exists():
   z=read(dest);assert z['http_status']==200 and z['source_sha256']==sha(src)
   t=z['actual_transcription'];w=t['words']
   a0=norm(''.join(x[1]for x in item['lines']));b0=norm(''.join(x['text']for x in w))
   m=SequenceMatcher(None,a0,b0,autojunk=False)
   data.update(actual=b0,start=w[0]['start']if w else None,end=w[-1]['end']if w else None,ratio=round(m.ratio(),3),changes=[(a0[i:j],b0[l:h])for tag,i,j,l,h in m.get_opcodes()if tag!='equal'],asr=rel(dest),ok=m.ratio()==1)
 save(d/'state.json',data);print(k,data.get('ratio'),str(data.get('changes'))[:129],flush=True)
if __name__=='__main__':
 done=set()
 for _ in range(160):
  rows=list(jobs3());batch=[j for j in rows if j[0]not in done]
  with ThreadPoolExecutor(3)as pool:
   for fut in [pool.submit(inspect3,z)for z in batch]:
    try:fut.result()
    except Exception as err:print('QC exception',type(err),str(err)[:120],flush=True)
  done.update(j[0]for j in batch)
  if len(done)==31 or 'once'in sys.argv:break
  time.sleep(20)
