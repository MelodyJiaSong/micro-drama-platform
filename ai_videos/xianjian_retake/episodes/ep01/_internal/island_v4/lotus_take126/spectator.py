from units import *
from tools.review_codex import task_permissions,session_from_log
from cutsheet import cut
import shutil
name=sys.argv[1];r=W/name
results=read(r/'cut.json')
p=(Path('.audit/adhoc_agents/2026-12-25')/('lotus126'+name)).resolve()
p.mkdir(parents=True,exist_ok=True)
out=p/'conclusion.txt';log=p/'events.jsonl';files=[]
if not (p/'dispatch.json').exists():
 for j,(a,b) in enumerate([(1,7),(8,14),(15,22)]):
  key='actual'+name+str(j);cut(r,a,b,key)
  f=W/(key+'.jpg');dst=p/f.name;shutil.copyfile(f,dst);files.append(dst)
 args,evidence=task_permissions(Path.cwd(),p,p)
 text='独立观众看片，只看本次三张新剪辑的按镜顺序抽帧，左上角是序号与镜内帧。青年刚经过一场险斗，着急为亲人求药。本段只剪到第一次乘叶抵岸，后续尚未拍摄。片中 M008 咦？没沉？M011 嘿，还真能走！M017 哎哟！M018 我没动啊。M020 这荷叶自己会动！只审可见动作因果、空间连续、难懂处，不评价声音和没看到的部分。指出会打断理解的明显问题和一般表现建议，分开写，按镜号。不要调用任何工具或访问文件。中文300字内。'
 write(p/'dispatch.json',dict(phase='screen-rough',stamp=utc(),permissions=evidence,source=results['sha'],prompt=text,images={x.name:sha(x)for x in files}))
 with log.open('xb')as events,(p/'stderr.txt').open('xb')as err:
  cmd=[shutil.which('codex.cmd')or 'codex','exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(out)]
  proc=sp.run(cmd+[v for x in files for v in ('-i',str(x))]+['-'],input=text.encode('utf8'),cwd=p,stdout=events,stderr=err,timeout=480)
if out.exists():
 info=dict(session=session_from_log(log.read_text('utf8')),source=read(p/'dispatch.json')['source'],conclusion=out.read_text('utf8'))
 write(r/'independent.json',info);print(info['conclusion'])
else:print(log.read_text('utf8')[-154:],(p/'stderr.txt').read_text('utf8')[-149:])
