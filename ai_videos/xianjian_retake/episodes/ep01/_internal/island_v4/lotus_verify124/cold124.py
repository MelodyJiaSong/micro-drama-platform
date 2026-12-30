from core import *
from tools.review_codex import task_permissions,session_from_log
from datetime import datetime
f=U/'preview.json'
doc=read(f)
audit=Path('.audit/adhoc_agents/2026-12-25/lotus124c').resolve()
files=[audit/f'prev{i}.jpg'for i in range(8)]
text='你是第一次接触这段戏的观众，只看这次随附的图文，不调用工具、不查文件。先用自己的话复述故事，判断是否能看懂目标、行动原因、所取物、每一次转折及结尾。按编号说明困惑和必须修正的硬伤，区分仍可加强的表现。请给出明确结论。审看范围限叙事、分镜与台词文字，不评价配音或实拍。五张图按镜头编号顺序覆盖全段，最后三张是关键时刻的连续抽帧。以下为片中动作、台词与其中的回忆声。\\n'
for i,item in enumerate(doc['items'],1):
 text+=f"M{i:03} {item['t']:.2f}–{item['end']:.2f} "+item['detail']+'\n'
 if i==24:text+='回忆里的声音响起，延续到下一镜前半「拿这柄破天锤，把阵中六具石像逐一敲碎。」\n'
p=Path('.audit/adhoc_agents/2026-12-25/lotus124cold').resolve()
p.mkdir(parents=True,exist_ok=True)
out=p/'conclusion.txt'; log=p/'events.jsonl'
if not (p/'dispatch.json').exists():
 args,evidence=task_permissions(Path.cwd(),p,p)
 write(p/'dispatch.json',dict(phase='cold-read',stamp=datetime.now().isoformat(),permissions=evidence,source=sha(f),prompt=text,images={x.name:sha(x)for x in files}))
 with log.open('xb')as results,(p/'stderr.txt').open('xb')as err:
  cmd=[shutil.which('codex.cmd')or 'codex','exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(out)]
  proc=subprocess.run(cmd+[v for x in files for v in ('-i',str(x))]+['-'],input=text.encode('utf8'),cwd=p,stdout=results,stderr=err,timeout=500)
if out.exists():
 print(session_from_log(log.read_text('utf8')),out.read_text('utf8')[:267])
else:print(log.read_text('utf8')[-154:],(p/'stderr.txt').read_text('utf8')[-149:])

