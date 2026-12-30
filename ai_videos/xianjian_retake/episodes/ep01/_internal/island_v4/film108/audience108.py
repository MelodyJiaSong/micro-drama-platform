from common108 import *
from tools.review_codex import task_permissions,session_from_log
def review(label,plan,question,refs):
 p=R/'.audit/adhoc_agents'/now()[:10]/('island-108-'+sha(plan)[:12])/label;p.mkdir(parents=True,exist_ok=True)
 out=p/'response.txt';log=p/'events.jsonl'
 if not (p/'dispatch.json').exists():
  args,ev=task_permissions(R,p,p)
  save(p/'dispatch.json',dict(plan=sha(plan),at=now(),question=question,permissions=ev,refs={rel(f):sha(f)for f in refs}))
  cmd=[shutil.which('codex.cmd')or shutil.which('codex'),'exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(out)]
  with log.open('xb')as stream:sp.run(cmd+[v for q in refs for v in ('-i',str(q))]+['-'],cwd=p,input=question.encode('utf8'),stdout=stream,stderr=sp.STDOUT,timeout=650)
 if not out.exists():print(log.read_text(encoding='utf8',errors='replace')[-400:]);return
 tid=session_from_log(log.read_text(encoding='utf8',errors='replace'));assert tid
 answer=rd(out).strip();save(W/(label+'.json'),dict(thread=tid,conclusion=answer,evidence=rel(p/'dispatch.json'),source=sha(p/'dispatch.json'),receipt=rel(log)));print(answer)
if __name__=='__main__':
 plan=W/'plan.json'
 question='你是独立冷观众，本次只审即将拍摄的图文稿。附图一是各组的独立素材，图二是六段白模走位节选。承接上集少年为救亲渡海求药，本批镜头到林战结束即止。逐组审读这十一组，检查观众能否理解剧情及交锋，发话人、视线和动作衔接、道具与同色双小怪、大怪何时参与、说话口型与时机。判断是否有开拍前必须改的实质问题，给 1–5 分并说明。第一行明确通过或退回。中文 400 字内。不运行工具，不读写文件，不声称已看成片。\n'+'\n'.join(k+' '+rd(W/k/'prompt.txt')for k in keys)
 review('cold',plan,question,[W/'assets.jpg',W/'guides.jpg'])

