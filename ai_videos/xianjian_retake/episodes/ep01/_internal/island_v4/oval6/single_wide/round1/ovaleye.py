from ovalbrief import *
from tools.review_codex import task_permissions,session_from_log
def view(tag):
 p=R/'.audit/adhoc_agents/2026-12-23'/('grove-wide-'+sha(T/'trial.json')[:10])/tag;p.mkdir(parents=True,exist_ok=True)
 out=p/'response.txt';log=p/'events.jsonl'
 brief='你是唯一独立冷眼观众。只审当前完整24秒无台词林战画面试拍稿与按序所附五张远景定位图。能否看懂意图、谁在攻击谁、动作和因果、攻守距离与放风先后、逃出路径，是否愿意看下去？有无影响这次试拍的必改项？先明确通过或不通过，接着用中文回答300字内。只审图和故事，不声称看过成片。不运行工具，不读写文件。\n'+(T/'prompt.txt').read_text('utf8')
 refs=[R/q['upload']for q in rd(T/'trial.json')['refs']]
 if not (p/'dispatch.json').exists():
  args,ev=task_permissions(R,p,p)
  wr(p/'dispatch.json',dict(trial=sha(T/'trial.json'),at=datetime.datetime.now().isoformat(),question=brief,permissions=ev,refs={rel(f):sha(f)for f in refs}))
  cmd=[shutil.which('codex.cmd')or shutil.which('codex'),'exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(out)]
  with log.open('xb')as stream:subprocess.run(cmd+[v for q in refs for v in ('-i',str(q))]+['-'],cwd=p,input=brief.encode('utf8'),stdout=stream,stderr=subprocess.STDOUT,timeout=650)
 if not out.exists():print(log.read_text(encoding='utf8',errors='replace')[-400:]);return
 tid=session_from_log(log.read_text(encoding='utf8',errors='replace'));assert tid
 answer=out.read_text(encoding='utf8').strip();wr(T/'review.json',dict(thread=tid,conclusion=answer,evidence=rel(p/'dispatch.json'),source=sha(p/'dispatch.json'),receipt=rel(log)));print(answer)
if __name__=='__main__':view('audience')
