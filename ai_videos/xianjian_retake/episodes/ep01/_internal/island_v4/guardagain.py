from guardbase import *
from tools.review_codex import task_permissions,session_from_log
first=read(L/'round1/check.json');tid=first['thread']
path=(root/first['evidence']).parent
p=path/'recheck';p.mkdir(exist_ok=True)
args,evidence=task_permissions(root,p,p)
brief=read(L/'brief.json');q=brief['question']+'\n请复核你退回的四项是否已就拍摄稿解决，判断本次是否可拍。只看所给资料，不用工具。白模是已定动作的时间和走位参考，俯视附件是六个格挡瞬间，真人刀身角度与手部细节由修订稿控制。以下为新稿全文，前后文与首次图片沿用。只答明确通过或退回及理由，250字。\n'+brief['context']+'\n'+'\n\n'.join(row['prompt']for row in read(L/'proposal.json').values())
save(L/'dispatch_request.json',dict(question=q,brief=sha(L/'brief.json'),proposal=sha(L/'proposal.json')))
dest=p/'response.txt';log=p/'events.jsonl'
if not(p/'dispatch.json').exists():
 save(p/'dispatch.json',dict(at=stamp(),permissions=evidence,previous=first,question=q,refs={rel(t):sha(t) for t in [L/'top.jpg',W/'editor.jpg',W/'guards.jpg',loc/'assets.jpg']}))
 cmd=[shutil.which('codex.cmd')or shutil.which('codex'),'exec',*args,'resume','--skip-git-repo-check','--json','-o',str(dest),'-i',str(L/'top.jpg'),tid,'-']
 with log.open('xb')as fp:subprocess.run(cmd,cwd=path,input=q.encode('utf8'),stdout=fp,stderr=subprocess.STDOUT,timeout=480)
if not dest.exists() or not dest.stat().st_size:print(log.read_text('utf8',errors='ignore')[-449:]);raise RuntimeError('no reply')
r=session_from_log(log.read_text('utf8',errors='ignore'));assert r==tid
obj=dict(thread=r,conclusion=dest.read_text('utf8').strip(),evidence=rel(p/'dispatch.json'),source=sha(p/'dispatch.json'),receipt=rel(log))
save(L/'check.json',obj);print(obj['conclusion'])
