from plan5 import *
import zipfile
from editing import write_caps
from concurrent.futures import ThreadPoolExecutor
from screen import ffcmd
master=read(dest/'s7-s16.json')
o=b/'offline'/out('s7-s16').name
def pair(sid):
 sheet=read(dest/(sid+'.json'));length=sheet['duration']
 path=b/'offline'/sid;path.mkdir(exist_ok=True,parents=True)
 write_caps([(v['t'],v['end'],v['text'])for v in sheet['cues']],path/'zh.srt')
 start=next(i['t']for i in master['chapters']if i['id']==sid)
 def mark(f):return ffcmd('-i',f,'-map','0:a','-c','copy','-f','hash','-')
 m=mark(root/sheet['audio'])
 with zipfile.ZipFile(path/'market_review.zip','w')as zp:
  for mode,tag in [('story','故事板'),('reference','候选参考')]:
   target=path/(mode+'.mp4')
   ffcmd('-y','-ss',start,'-i',o/target.name,'-i',root/sheet['audio'],'-i',path/'zh.srt','-map','0:v','-map','1:a','-map','2:s','-t',length,'-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-vf','fps=24,format=yuv420p','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=zho','-movflags','+faststart',target)
   streams=probe(target)['streams']
   assert len(streams)==3 and int(streams[0]['nb_frames'])==frames(length)and abs(float(streams[1]['duration'])-length)<.049,(mode,sid,length,streams[0]['nb_frames'])
   assert mark(target)==m,(sid,mode)
   ffcmd('-xerror','-i',target,'-f','null','-')
   zp.write(target,arcname=sid+'_'+tag+'.mp4')
  zp.write(path/'zh.srt',arcname='简体中文字幕.srt')
 with zipfile.ZipFile(path/'market_review.zip')as z:assert z.testzip()is None
 shutil.copy2(path/'market_review.zip',out(sid)/'market_review.zip')
 save(path/'checked_final.json',dict(id=sid,sha=sha(out(sid)/'market_review.zip'),audio=m.decode(),frames=frames(length)))
 print(sid,frames(length),'OK',flush=True)
with ThreadPoolExecutor(3)as pool:list(pool.map(pair,['s'+str(n)for n in ns if not(b/'offline'/('s'+str(n))/'checked_final.json').exists()]))

