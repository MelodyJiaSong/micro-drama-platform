from units import *
from tools.review_codex import task_permissions,session_from_log
from cutsheet import cut
import shutil
name=sys.argv[1];r=W/name
results=read(r/'cut.json')
p=(Path('.audit/adhoc_agents/2026-12-26')/('lotus128'+name)).resolve()
p.mkdir(parents=True,exist_ok=True)
out=p/'conclusion.txt';log=p/'events.jsonl';files=[]
if not (p/'dispatch.json').exists():
 for j,(a,b) in enumerate([(1,13),(14,26),(27,39),(40,52),(53,64),(65,75)]):
  key='actual'+name+str(j);cut(r,a,b,key)
  f=W/(key+'.jpg');dst=p/f.name;shutil.copyfile(f,dst);files.append(dst)
 args,evidence=task_permissions(Path.cwd(),p,p)
 text='独立观众审看这条2分55秒粗剪。只看本次六张按顺序提取的成片抽帧，M 是剪辑标记，冒号后是镜内帧号，镜号有跳号，跳号本身不是穿帮。青年为亲人求药。片中对白为 咦没沉、嘿还真能走、哎呦我没动啊、这荷叶自己会动、拿这柄破天锤把阵中六具石像逐一敲碎、雪莲子、婶婶等我回来、是菩萨可不能砸、只剩最后一尊了、仙灵洞天。请只审可见动作因果、空间连续、叙事难懂处，区分硬伤和建议。不要评价声音和没看到的部分，不调用任何工具或访问文件。中文300字内。'
 write(p/'dispatch.json',dict(phase='screen-rough',stamp=utc(),permissions=evidence,source=results['sha'],prompt=text,images={x.name:sha(x)for x in files}))
 with log.open('xb')as events,(p/'stderr.txt').open('xb')as err:
  cmd=[shutil.which('codex.cmd')or 'codex','exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(out)]
  proc=sp.run(cmd+[v for x in files for v in ('-i',str(x))]+['-'],input=text.encode('utf8'),cwd=p,stdout=events,stderr=err,timeout=480)
if out.exists():
 info=dict(session=session_from_log(log.read_text('utf8')),source=read(p/'dispatch.json')['source'],conclusion=out.read_text('utf8'))
 write(r/'independent.json',info);print(info['conclusion'])
else:print(log.read_text('utf8')[-154:],(p/'stderr.txt').read_text('utf8')[-149:])
