from inventory import *
import wave
def prep(key,rows):
 p=w/'sync'/key;p.mkdir(parents=True,exist_ok=True)
 if (p/'timeline.json').exists():return
 log=[];elapsed=0;sr=24000
 with wave.open(str(p/'source.wav'),'wb') as out:
  out.setnchannels(1);out.setframerate(sr);out.setsampwidth(2)
  for sid,n,a,b,f,sc in rows:
   if sc['part']=='ep01':
    source=sh/sc['sheet'];media=source.parent/b['clip'];start=0;span=(b['end']-b['start'])/24
   else:
    board=b.get('board')
    row=board or b['clips'][0]
    entry=f['media'][row['media']];media=Path(entry.get('audio') or entry['video'])
    fps=1 if board else f['fps']
    start=row['start']/fps;span=(row['end']-row['start'])/fps
   assert media.exists(),media
   pcm=subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-ss',str(start),'-i',media,'-t',str(span),'-vn','-ac','1','-ar',str(sr),'-f','s16le','pipe:1'])
   samples=round(span*sr)
   assert abs(len(pcm)//2-samples)<sr*.12,(media,start,span,len(pcm)//2/sr)
   out.writeframes(pcm[:samples*2].ljust(samples*2,b'\0'))
   log.append(dict(shot=a['id'],t=elapsed/sr,end=(elapsed+samples)/sr,source=media.as_posix(),start=start,duration=span))
   elapsed+=samples
 save(p/'timeline.json',log)
def run(pair):
 try:prep(*pair)
 except Exception as exc:print(pair[0],exc,flush=True)
if __name__=='__main__':
 todo=collections.defaultdict(list)
 for k,sc,sid,n,a,b,f,v in iterate():
  if k!='s44':todo[k].append((sid,n,a,b,f,sc))
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(run,todo.items()))
 print(len(list((w/'sync').glob('*/timeline.json'))))
