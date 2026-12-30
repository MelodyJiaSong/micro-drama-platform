from common112 import *
from tools.review_codex import task_permissions,session_from_log
def review(label,plan,question,refs):
 p=R/'.audit/adhoc_agents'/now()[:10]/('island-112-'+sha(plan)[:12])/label;p.mkdir(parents=True,exist_ok=True)
 out=p/'response.txt';log=p/'events.jsonl'
 if not (p/'dispatch.json').exists():
  args,ev=task_permissions(R,p,p)
  save(p/'dispatch.json',dict(plan=sha(plan),at=now(),question=question,permissions=ev,refs={rel(f):sha(f)for f in refs}))
  cmd=[shutil.which('codex.cmd')or shutil.which('codex'),'exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(out)]
  with log.open('xb')as stream:sp.run(cmd+[v for q in refs for v in ('-i',str(q))]+['-'],cwd=p,input=question.encode('utf8'),stdout=stream,stderr=sp.STDOUT,timeout=650)
 if not out.exists():print(log.read_text(encoding='utf8',errors='replace')[-400:]);return
 tid=session_from_log(log.read_text(encoding='utf8',errors='replace'));assert tid
 answer=rd(out).strip();save(W/(label+'.json'),dict(thread=tid,conclusion=answer,evidence=rel(p/'dispatch.json'),source=sha(p/'dispatch.json'),receipt=rel(log)));print(answer)

doc=out/'audio_preview.json'
d=read(doc)
texts=' '.join(str(k+1)+' '+p['detail'] for k,p in enumerate(d['items']) if k>=8 and (k<49 or 82<=k<104))
ask='作为第一次观看这出戏的独立观众，只读所附故事板和地图。用普通中文检查能否读出两类荷叶差别、青年如何发现脚下的变化、如何从空莲蓬认出原地、两台的走法和前后逻辑。图中小白字是素材序号，不是播放顺序，按从左到右从上到下看。图3全图、图4为两台走位，图5为取莲子位置。此次请重点查看荷叶发现、绕回原地两场，其他场次仅为上下文。不要调用工具。仅返回不超过170个汉字的关键问题及是否有阻断。'+texts
review('viewer',doc,ask,[W/'face.jpg',W/'gap.jpg',W/'maps/atlas.jpg',W/'maps/15.jpg',W/'maps/07.jpg'])
