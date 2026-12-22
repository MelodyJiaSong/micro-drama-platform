from common_s import *
from tools.review_codex import task_permissions,session_from_log
directory=root/'.audit/adhoc_agents/2026-12-21/s1-summit'
directory.mkdir(parents=True,exist_ok=True)
def ask(tag,brief,attachments=[]):
 p=directory/tag;p.mkdir(exist_ok=True);dest=p/'response.txt';log=p/'events.jsonl'
 args,evidence=task_permissions(root,p,p)
 if not (p/'dispatch.json').exists():
  save(p/'dispatch.json',dict(at=stamp(),permissions=evidence,question=brief,refs={rel(q):sha(q)for q in attachments}))
  command=[shutil.which('codex.cmd')or shutil.which('codex'),'exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(dest)]
  with log.open('xb')as out: subprocess.run(command+[v for q in attachments for v in ('-i',str(q))]+['-'],cwd=p,input=brief.encode('utf8'),stdout=out,stderr=subprocess.STDOUT,timeout=650)
 if not dest.exists():print(log.read_text(encoding='utf8',errors='replace')[-400:]);return
 tid=session_from_log(log.read_text(encoding='utf8',errors='replace'));assert tid
 obj=dict(thread=tid,conclusion=dest.read_text(encoding='utf8').strip(),evidence=rel(p/'dispatch.json'),source=sha(p/'dispatch.json'),receipt=rel(log))
 save(work/(tag+'.json'),obj);print(obj['conclusion'])
if __name__=='__main__':
 q='你是唯一独立冷眼观众，仅读下方完整八段正片拍摄稿和参考资产缩图，检查动作能否读懂、是否像真实山河、观众能否理解追逐目的，并判断是否理解故事、愿意看下去。人物为什么飞进洞，剑和人的运动、卧房道具与人物关系、情绪、对白是否连贯？指出有无影响拍摄的必改项。回答350字内，给明确的通过或不通过结论和段落证据。仅评故事和分镜，不声称看过成片。不调用工具，不读写项目文件。\n'
 ask('audience',q+'\n'.join((pack(k)/'prompt.txt').read_text('utf8')for k in groups),[work/'refs.jpg'])

