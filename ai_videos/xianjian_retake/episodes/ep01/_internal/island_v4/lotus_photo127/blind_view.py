from base import *
from tools.review_codex import task_permissions,session_from_log
from datetime import datetime
tag=sys.argv[1]
d=read(Z/'preview.json')
p=Path('.audit/adhoc_agents/2026-12-25', 'lotus127-'+tag).resolve()
p.mkdir(exist_ok=True,parents=True)
log=p/'events.jsonl';out=p/'result.txt'
if not (p/'dispatch.json').exists():
 args,evidence=task_permissions(Path.cwd(),p,p)
 images=[]
 for k in range(4):
  f=p/('audit'+str(k)+'.jpg');shutil.copyfile(F/f.name,f);images.append(f)
 text='独立机位质检。只看四张附图，按行各两镜，一共80镜，每镜A为环境材质、天光、外观定稿，不取构图与物件布置；B为该机位空景，不含人物、角色雕像、可交互物与剧情道具；C为最终拍摄位置与构图，蓝为人。不得使用工具或查文件。先在不读剧本的前提下看图，按号举例说明人在哪侧、靠什么、踩在哪里、物件位置如何。再找会影响拍摄的矛盾，尤其支撑、水线和有无明显玩具质感的外观图，不把A当机位，不把B当动作图。区分能断定的错误、需要结合原图确认的情况和一般风险。只说能看清的。中文500字内。'
 dump(p/'dispatch.json',dict(when=datetime.now().astimezone().isoformat(),source=sha(Z/'preview.json'),permissions=evidence,prompt=text,images={q.name:sha(q)for q in images}))
 with log.open('xb')as events,(p/'stderr.txt').open('xb')as err:
  cmd=[shutil.which('codex.cmd')or 'codex','exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(out)]
  proc=sp.run(cmd+[v for x in images for v in ('-i',str(x))]+['-'],input=text.encode('utf8'),cwd=p,stdout=events,stderr=err,timeout=480)
if out.exists():
 rec=dict(source=read(p/'dispatch.json')['source'],session=session_from_log(log.read_text('utf8')),conclusion=out.read_text('utf8'))
 dump(F/('observer-'+tag+'.json'),rec); print(rec['conclusion'])
else:print(log.read_text('utf8')[-199:],(p/'stderr.txt').read_text('utf8')[-199:])
