from common48 import *
from tools.review_codex import task_permissions,session_from_log
directory=root/'.audit/adhoc_agents/2026-12-21/x48'
directory.mkdir(parents=True,exist_ok=True)
prompt=work/'prompts/turn.txt'
result=directory/'response.txt'
log=directory/'events.jsonl'
intro='你是唯一独立试镜观众。只看下列完整试镜导演稿与所附选角照。只回答能否开拍、你读到的动作意图、表演和节奏风险，共不超过160中文字符。不要用工具，不要做其他事，不读写文件，不查项目，不制作媒体。'
args,evidence=task_permissions(root,directory,directory)
snapshot=directory/'X48.jpg'
ff('-i',src,'-vf','scale=440:-2','-q:v',3,snapshot)
payload=intro+'\n'+prompt.read_text(encoding='utf8')
audit=directory/'dispatch.json'
if not audit.exists():
 save(audit,dict(time=ts(),prompt=sha(prompt),image=sha(src),preview=sha(snapshot),question=intro,scope='X48 单人试镜，前一入口无可用审稿记录，另用独立 Codex CLI。',permissions=evidence))
 with log.open('xb')as out:
  cmdline=[shutil.which('codex.cmd')or shutil.which('codex'),'exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(result),'-i',str(snapshot),'-']
  r=subprocess.run(cmdline,cwd=directory,input=payload.encode('utf8'),stdout=out,stderr=subprocess.STDOUT,timeout=700)
  print(ts(),r.returncode)
if result.exists():
 value=result.read_text(encoding='utf8').strip()
 tid=session_from_log(log.read_text(encoding='utf8',errors='replace'))
 assert tid and value
 save(work/'independent.json',dict(reviewer='独立 Codex '+tid,opinion=value,prompt=sha(prompt),input=sha(src),log=rel(log),dispatch=rel(audit)))
 print(tid,value)

