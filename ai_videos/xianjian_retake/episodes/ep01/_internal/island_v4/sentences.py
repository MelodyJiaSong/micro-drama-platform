from act import *
from axisplan import viewer
import shutil
def again():
 first=rd(G/'nativewhole.json')
 p=R/first['evidence'];p=p.parent
 assert first['source']==sha(R/first['evidence'])and all(sha(R/j)==h for j,h in rd(R/first['evidence'])['refs'].items())
 assert rd(G/'checkact.json')['sha']==sha(res)
 tf=G/'transcripts/master.json'
 a=rd(tf)['actual_transcription'];assert rd(G/'transcripts/master.start.json')['video']==sha(res)
 lines=[]
 for x,y in [(196,224),(255,275),(317,345)]:
  lines.append(str(x)+'–'+str(y)+'秒 '+' '.join(w['text']for w in a['words']if x<=w['start']<y))
 brief='接续你对同一版整集的审查。上次给的每镜单帧没有声音，无法核对拒酒和学剑之约是否说清。现在给出这条实际成片文件的远程语音识别结果，可能有同音误字，以及三段加密抽帧。请结合图文复核你前一次指出的两处必改和赶人动机。从有声片观众角度判断是否还存在必改。仅看给定资料，不声称听过声音或看了连续视频。不调用工具，不派任务。开头写通过或不通过，给具体证据和仍有的限制，220字以内。\n'+'\n'.join(lines)
 file=G/'connections.jpg'
 if not file.exists():grid(res,[(int(s*24),str(s))for s in [202,207,209,211,214,216,218,221,223,255,257,259,264,265.8,266.4,267,268,269,270,271,272,273,274,275,318,322,324,327,328,330,334,337,339,341,343]],'native/connections',5,222)
 args,evidence=viewer.task_permissions(R,p,p)
 result=p/'more.txt';log=p/'more.jsonl';dispatch=p/'more.json'
 if not dispatch.exists():
  save(dispatch,dict(permissions=evidence,question=brief,first=first,source=sha(res),refs={rel(z):sha(z)for z in [file,tf]}))
  cmd=[shutil.which('codex.cmd')or shutil.which('codex'),'exec',*args,'--skip-git-repo-check','resume','--json','--output-last-message',str(result),'-i',str(file),first['thread'],'-']
  with log.open('xb')as out:subprocess.run(cmd,cwd=p,input=brief.encode('utf8'),stdout=out,stderr=subprocess.STDOUT,timeout=360)
 if result.exists():
  tid=viewer.session_from_log(log.read_text('utf8',errors='replace'));assert tid==first['thread'],tid
  save(G/'supplement.json',dict(thread=tid,result=result.read_text('utf8').strip(),sha=sha(res),evidence=rel(dispatch),receipt=rel(log)))
  print(result.read_text('utf8'))
 else:print(log.read_text('utf8',errors='replace')[-390:])
if __name__=='__main__':again()
