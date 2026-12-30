from units import *
from tools.review_codex import task_permissions
from cutsheet import cut
import shutil
name=sys.argv[1];r=W/name
results=read(r/'cut.json');prev=read(W/'first22a/independent.json')
p=Path('.audit/adhoc_agents/2026-12-25/lotus126first22a').resolve()
out=p/(name+'.txt');log=p/(name+'.jsonl')
if not (p/(name+'.input.json')).exists():
 files=[]
 for j,(a,b) in enumerate([(1,8),(9,15),(16,24)]):
  key='actual'+name+str(j);cut(r,a,b,key)
  f=W/(key+'.jpg');dst=p/f.name;shutil.copyfile(f,dst);files.append(dst)
 args,evidence=task_permissions(Path.cwd(),p,p)
 text='作为原独立审看者再看本轮修订，按上次标准复查之前指出的问题，尤其是行动因果。M003p与M003、M018p与M018分别为同一镜号的两段剪接。只看这三张新抽帧，不要调用工具。区分影响理解的问题、画面建议和无法确定的，中文220字以内。'
 write(p/(name+'.input.json'),dict(stamp=utc(),reviewer=prev['session'],permissions=evidence,source=results['sha'],prompt=text,images={x.name:sha(x)for x in files}))
 with log.open('xb')as events,(p/(name+'.err')).open('xb')as err:
  cmd=[shutil.which('codex.cmd')or 'codex','exec',*args,'resume',prev['session'],'--json','-o',str(out)]+[v for x in files for v in ('-i',str(x))]+['-']
  proc=sp.run(cmd,input=text.encode('utf8'),cwd=p,stdout=events,stderr=err,timeout=480)
if out.exists()and out.stat().st_size>2:
 info=dict(session=prev['session'],source=read(p/(name+'.input.json'))['source'],conclusion=out.read_text('utf8'))
 write(r/'independent.json',info);print(info['conclusion'])
else:print((p/(name+'.err')).read_text('utf8')[-220:])
