from sluice_ready import out,work as orig,review
import screen
screen.work=out
import editing
editing.work=out
editing.stage=out/'edit'
editing.stage.mkdir(exist_ok=True)
editing.release=editing.ep/'previews/s1_abyss_cut'
editing.package=editing.release/'_internal'
import align
align.story=editing.read(review)
from align import *
import qc_edit
import traceback
def voicecheck(k,f):
 dest=work/'transcripts'
 dest.mkdir(exist_ok=True)
 src=dest/(k+'.mp3')
 req=dest/(k+'.start.json')
 result=dest/(k+'.json')
 if not req.exists()and not result.exists():
  ffcmd('-y','-i',f,'-vn','-ar','16000','-ac',1,'-b:a','56k',src)
  args=['transcribe','--audio',str(src),'--out',str(result),'--authorization','用户已授权本次 S1 重拍，远程核对对白、字幕和时间。']
  with req.open('x',encoding='utf8')as fp:json.dump(dict(original=rel(f),video=sha(f),audio=sha(src),stamp=stamp()),fp)
  invoke('creation transcribe',dict(argv=args,original=rel(f),source=RequestLog.file(src),target=rel(result)),lambda:MediaClient().provider_cli('creation',args))
 if result.exists():
  p=read(result)
  assert p['http_status']==200 and p['source_sha256']==sha(src)and read(req)['video']==sha(f)
  return p['actual_transcription']
def inspect_one(k):
 try:
  if not (work/'screen'/(k+'.json')).exists():analyze(k)
  if k not in ('g1','g2','st24','st23','st25','st1','st19','st21'):
   t=voicecheck(k,clip(k))
   if t:print(k,t['text'],flush=True)
 except BaseException as ex:
  print(k,'check',str(ex)[:174],flush=True)
def watch():
 queue={'g'+str(i)for i in range(1,9)}
 with ThreadPoolExecutor(3)as pool:
  for _ in range(560):
   for k in sorted(queue.copy()):
    p=work/'ledger'/('ep1_s1_'+k+'.json')
    if not p.exists():continue
    try:row=read(p)
    except Exception:continue
    if row['status']in ('stored','failed','check'):
     queue.remove(k)
     if row['status']=='stored':pool.submit(inspect_one,k)
   if not queue:break
   time.sleep(5)
if __name__=='__main__':
 if sys.argv[1]=='watch':watch()
 elif sys.argv[1]=='sheet':
  a,b,t,secs,rate=sys.argv[2:];sheet(clip(a),b,float(rate),float(t),float(secs),256,4)
 elif sys.argv[1]=='markers':
  for k in sys.argv[2:]:
   if (work/'transcripts'/(k+'.json')).exists():markers(k)
 else:
  for k in sys.argv[1:]:inspect_one(k)

