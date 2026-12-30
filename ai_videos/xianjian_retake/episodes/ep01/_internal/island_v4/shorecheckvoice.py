"""Only recover the already submitted six-line performance. No new generation."""
from shore import *
from common_s import MediaClient, invoke, RequestLog
vdir=W/'performance'
job='5e73a729-23c3-5d68-aab0-79b69d0dbda8'
def fetch():
 assert rd(vdir/'request.json')['request_id']==job
 if rd(screen/'_internal/edit.json')['currentAudio']['fightvoice']:
  print('voice already included');return
 c=MediaClient()
 z=invoke('GET /v1/jobs',dict(job_id=job,purpose='第三集精剪回收林战原六句心声'),lambda:c.request('GET',f'/v1/jobs/{job}',timeout=30))
 save(vdir/'last.json',z);print(z['state'],flush=True)
 if z['state']!='completed':return
 f=vdir/'asr.json';dest=vdir/'transcript.json'
 if not f.exists():
  paths=invoke('GET artifacts',dict(job_id=job,output=rel(vdir)),lambda:c.download(job,vdir))
  p=next(Path(x)for x in paths if Path(x).suffix.lower()in ('.wav','.mp3','.m4a'))
  assert p.is_file() and p.resolve().is_relative_to(vdir.resolve())
  args=['transcribe','--audio',str(p),'--out',str(dest),'--authorization','核对第三集原风咒六句心声，不重发生成。']
  save(f,dict(sha=sha(p),path=rel(p)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(p),target=rel(dest)),lambda:c.provider_cli('creation',args))
 if not dest.exists():
  print('transcript unavailable');return
 p=R/rd(f)['path'];assert p.is_file()and sha(p)==rd(f)['sha']
 data=rd(dest)['actual_transcription']['words']
 times=[(ch,t['start'],t['end'])for t in data for ch in norm(t['text'])]
 expected=''.join(norm(t)for a,b,t in subs);actual=''.join(t[0]for t in times)
 print(actual,flush=True)
 if expected!=actual:
  print('please review text before use');return
 k=0;pieces=[]
 for a,b,t in subs:
  count=len(norm(t));start=max(0,times[k][1]-.045);stop=times[k+count-1][2]+.105;k+=count
  if k<len(times):stop=min(stop,times[k][1]-.04)
  print(t,round(stop-start,2),'of',round(b-a,2))
  if stop-start>=b-a+.20 or stop-start<.35:return
  pieces.append([rel(p),start,stop-start])
 save(vdir/'candidate.json',pieces)
 print('candidate ready for listening')
if __name__=='__main__':fetch()

