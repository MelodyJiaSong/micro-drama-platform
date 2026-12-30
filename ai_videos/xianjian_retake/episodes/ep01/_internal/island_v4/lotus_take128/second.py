from units import *
from tools.review_codex import task_permissions
from cutsheet import cut
import shutil
name=sys.argv[1];r=W/name
results=read(r/'cut.json');prev=read(W/'cutA/independent.json')
p=Path('.audit/adhoc_agents/2026-12-26/lotus128cutA').resolve()
out=p/(name+'.txt');log=p/(name+'.jsonl')
if not (p/(name+'.input.json')).exists():
 files=[]
 for j,(a,b) in enumerate([(19,27),(39,49),(50,60),(61,73)]):
  key='actual'+name+str(j);cut(r,a,b,key)
  f=W/(key+'.jpg');dst=p/f.name;shutil.copyfile(f,dst);files.append(dst)
 args,evidence=task_permissions(Path.cwd(),p,p)
 text='请作为同一位独立审看者，复核这次四张抽帧中你上次指出的硬伤，M045 的两行是同一段行程的两个机位。只判断对故事因果有严重影响的点，另列一般建议，别把未画出的内容当做已见。不要调用工具或访问其他文件。中文200字以内。'
 write(p/(name+'.input.json'),dict(stamp=utc(),reviewer=prev['session'],permissions=evidence,source=results['sha'],prompt=text,images={x.name:sha(x)for x in files}))
 with log.open('xb')as events,(p/(name+'.err')).open('xb')as err:
  cmd=[shutil.which('codex.cmd')or 'codex','exec',*args,'resume',prev['session'],'--json','-o',str(out)]+[v for x in files for v in ('-i',str(x))]+['-']
  proc=sp.run(cmd,input=text.encode('utf8'),cwd=p,stdout=events,stderr=err,timeout=480)
if out.exists()and out.stat().st_size>2:
 info=dict(session=prev['session'],source=read(p/(name+'.input.json'))['source'],conclusion=out.read_text('utf8'))
 write(r/'independent.json',info);print(info['conclusion'])
else:print((p/(name+'.err')).read_text('utf8')[-220:])
