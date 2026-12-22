from pass6 import *
import zipfile
from editing import write_caps
from concurrent.futures import ThreadPoolExecutor
from screen import ffcmd
k=int(sys.argv[1]);dest=dat(k);b=dest;out=lambda sid:target(k,sid);ns=range(groups6[k][0],groups6[k][1]+1);master=read(json6(k))
o=b/'offline'/out(main6(k)).name
def pair(sid):
 sheet=read(dest/(sid+'.json'));length=sheet['duration']
 path=b/'offline'/sid;path.mkdir(exist_ok=True,parents=True)
 if sheet["cues"]:write_caps([(v['t'],v['end'],v['text'])for v in sheet['cues']],path/'zh.srt')
 start=next(i['t']for i in master['chapters']if i['id']==sid)
 def mark(f):return ffcmd('-i',f,'-map','0:a','-c','copy','-f','hash','-')
 m=mark(root/sheet['audio'])
 with zipfile.ZipFile(path/'review.zip','w')as zp:
  for mode,tag in [('story','故事板'),('reference','候选参考')]:
   target=path/(mode+'.mp4')
   ffcmd('-y','-ss',start,'-i',o/target.name,'-i',root/sheet['audio'],*(['-i',path/'zh.srt']if sheet['cues']else []),'-map','0:v','-map','1:a',*(['-map','2:s']if sheet['cues']else []),'-t',length,'-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-vf','fps=24,format=yuv420p','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=zho','-movflags','+faststart',target)
   streams=probe(target)['streams']
   assert len(streams)==2+bool(sheet["cues"]) and int(streams[0]['nb_frames'])==frames(length)and abs(float(streams[1]['duration'])-length)<.049,(mode,sid,length,streams[0]['nb_frames'])
   assert mark(target)==m,(sid,mode)
   ffcmd('-xerror','-i',target,'-f','null','-')
   zp.write(target,arcname=sid+'_'+tag+'.mp4')
  if sheet["cues"]:zp.write(path/'zh.srt',arcname='简体中文字幕.srt')
 with zipfile.ZipFile(path/'review.zip')as z:assert z.testzip()is None
 shutil.copy2(path/'review.zip',out(sid)/'review.zip')
 save(path/'checked_final.json',dict(sheet=sha(json6(k,sid)),id=sid,sha=sha(out(sid)/'review.zip'),audio=m.decode(),frames=frames(length)))
 print(sid,frames(length),'OK',flush=True)
with ThreadPoolExecutor(3)as pool:list(pool.map(pair,['s'+str(n)for n in ns if not(b/'offline'/('s'+str(n))/'checked_final.json').exists()or read(b/'offline'/('s'+str(n))/'checked_final.json')['sheet']!=sha(json6(k,'s'+str(n)))]))

