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
review('cut_audience',p/'cut.json','独立观众复审拍摄样片，未锁片。只看随附实际剪后画面，不用工具，勿评声音。前四张是1到95镜的代表帧，后三张按每相邻两格为一切点的前后画面。青年刚结束林战赶去求药救婶，过水破六尊石像，止于桃林。评能否作为样片审看，问题请指出对应画面。检查动作、空间、道具、叙事因果和视觉连续性。以可供审看或建议退回开头，300字内。',[p/f for f in ['frames0.jpg','frames30.jpg','frames60.jpg','frames90.jpg','join0.jpg','join24.jpg','join48.jpg']])
