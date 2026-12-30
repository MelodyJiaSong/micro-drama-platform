from base115 import *
from tools.review_codex import task_permissions,session_from_log
def review(label,plan,question,refs):
 p=R/'.audit/adhoc_agents'/now()[:10]/('island-115-'+sha(plan)[:12])/label;p.mkdir(parents=True,exist_ok=True)
 out=p/'response.txt';log=p/'events.jsonl'
 if not (p/'dispatch.json').exists():
  args,ev=task_permissions(R,p,p)
  save(p/'dispatch.json',dict(plan=sha(plan),at=now(),question=question,permissions=ev,refs={rel(f):sha(f)for f in refs}))
  cmd=[shutil.which('codex.cmd')or shutil.which('codex'),'exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(out)]
  with log.open('xb')as stream:sp.run(cmd+[v for q in refs for v in ('-i',str(q))]+['-'],cwd=p,input=question.encode('utf8'),stdout=stream,stderr=sp.STDOUT,timeout=650)
 if not out.exists():print(log.read_text(encoding='utf8',errors='replace')[-400:]);return
 tid=session_from_log(log.read_text(encoding='utf8',errors='replace'));assert tid
 answer=rd(out).strip();save(W/(label+'.json'),dict(thread=tid,conclusion=answer,evidence=rel(p/'dispatch.json'),source=sha(p/'dispatch.json'),receipt=rel(log)));print(answer)

p=W/'edit35'
review('refined',p/'cut.json','独立观众检查剪辑后的三处改动，第一行到第二行是各段的连续帧，按行由左到右看。图一二看青年登铜褐叶和接下去站稳的过程，图三看第二尊落锤接倒塌，图四看重踩触发亮砖，图五为升桥和石刻。只看给的剪后实帧，不调用工具。能否作为非锁片的样片供用户审看？仍有明显跳接或错误请指出。以可供审看或建议退回开头，150字。',[p/('reviewfix%d.jpg'%j)for j in range(5)])
