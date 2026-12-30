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
review('bridge_final',p/'cut.json','独立核对这版拍摄样片最后两处修补。三张按行读，图一为升桥、图二过桥入桃林、图三为第二尊石像的省略剪辑。只据实际剪后帧检查画面连贯性，重点看切换后是否能看到人物凭空挪位，省略能否理解，可否交给用户审看。无需工具，不评声音，不作锁片。100字以内。',[p/f for f in ['S37-G06-1-actual.jpg','S37-G06-2-actual.jpg','reviewfix2.jpg']])
