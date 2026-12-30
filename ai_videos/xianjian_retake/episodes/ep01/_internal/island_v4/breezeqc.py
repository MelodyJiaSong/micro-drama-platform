from breezerefs import *
import common_s as m
import re, time
from difflib import SequenceMatcher
from concurrent.futures import ThreadPoolExecutor,as_completed
def norm(x):return re.sub('[^一-龥]','',x.replace('10','十').replace('6','六').replace('5','五').replace('1','一'))
path=T/'checks';path.mkdir(exist_ok=True)
plan=rd(T/'timing.json')
def check(k):
 row=rd(T/'ledger'/(k+'.json'));assert row['status']=='stored'
 src=R/row['path'];h=sha(src);assert h==row['sha']
 d=path/k;d.mkdir(exist_ok=True)
 if (d/'state.json').exists()and rd(d/'state.json')['sha']==h:return
 p=pack(k);text=(p/'prompt.txt').read_text('utf8')
 expected=re.findall(r'约([0-9.]+)秒 ([^：\n]+)：([^\n]+)',text)
 duration=plan['groups'][k]['duration']
 streams=info(src)
 video=next(x for x in streams if x['codec_name']=='h264')
 audio=next(x for x in streams if x['codec_name']=='aac')
 assert (video['width'],video['height'])==(1280,720) and abs(float(video['duration'])-duration)<=.15 and abs(float(audio['duration'])-duration)<=.2 and abs(int(video['nb_frames'])-duration*24)<=3,(k,streams)
 data=dict(path=rel(src),key=k,sha=h,duration=duration,expected=expected,ok=None)
 run(['-threads','3','-i',src,'-vf','fps=12/'+str(duration)+',scale=240:136,tile=4x3','-frames:v',1,'-q:v','2',d/'strip.jpg'])
 if expected:
  mp3=d/'sound.mp3';dest=d/'transcript.json';ticket=d/'ticket.json'
  if not ticket.exists():
   run(['-i',src,'-vn','-ar',16000,'-ac',1,'-b:a','64k',mp3])
   args=['transcribe','--audio',str(mp3),'--out',str(dest),'--authorization','第三集《仙灵岛》LY45 新版出片，核对实际说话内容与剪辑余量。']
   m.save(ticket,dict(original=h,source=sha(mp3),at=m.stamp()))
   try:m.invoke('creation transcribe',dict(argv=args,original=rel(src),source=m.RequestLog.file(mp3),target=rel(dest)),lambda:m.MediaClient().provider_cli('creation',args))
   except Exception as err:print('no transcription',k,str(err)[:160],flush=True)
  if dest.is_file():
   a=rd(dest);assert a['http_status']==200 and a['source_sha256']==sha(mp3)
   words=a['actual_transcription']['words']
   tx=norm(''.join(line[2]for line in expected));heard=norm(''.join(w['text'] for w in words));seq=SequenceMatcher(None,tx,heard,autojunk=False)
   data.update(first=words[0]['start']if words else None,last=words[-1]['end']if words else None,actual=heard,ratio=round(seq.ratio(),3),asr=rel(dest),ok=tx==heard,edits=[(tx[i:j],heard[a:b])for tag,i,j,a,b in seq.get_opcodes()if tag!='equal'])
 m.save(d/'state.json',data);print(k,h[:10],data.get('ratio'),str(data.get('edits'))[:118],flush=True)
def main():
 done=set()
 for j in range(230):
  stored={k for k in keys if (T/'ledger'/(k+'.json')).is_file() and rd(T/'ledger'/(k+'.json'))['status']=='stored'}
  with ThreadPoolExecutor(2)as executor:
   futs={executor.submit(check,k):k for k in stored-done}
   for f in as_completed(futs):
    k=futs[f]
    try:f.result()
    except Exception as ex:print(k,type(ex).__name__,str(ex)[:123],flush=True)
    done.add(k)
  if 'once'in sys.argv or len(done)==len(keys):break
  time.sleep(16)
if __name__=='__main__':main()
