from trace_sources import *
from datetime import datetime,timezone,timedelta
import re,sys
def freeze():
 if (W/'evidence.json').exists() or (A/'output.md').exists():raise FileExistsError('frozen')
 ctl=load(W/'control.json');v=load(W/'verdict.json'); measured=load(W/'measurements.json')
 assert v['sources']==ctl['sources']==ident(B/'m50')
 assert ctl['older']==ident(B/'m46')
 assert all(measured['m50'][t]['project']==item['project']and measured['m50'][t]['layout']==item['layout'] for t,item in v['sources'].items())
 assert not ctl['history_drift']
 for t in ('m50','m46'):
  assert measured[t]['lightingComparison']['equalValues']
  assert measured[t]['delta']['props']['unchanged']==31
 assert len([k for k in ctl['gallery'] if k.startswith('m50/')])==17
 for k,row in ctl['gallery'].items():
  if not k.startswith('m50/'):continue
  assert all(row.get(test,True) is not False for test in ('project','sha','view','source_digest','program_match')),(k,row)
  if 'atlas_sources' in row:assert all(row['atlas_sources'].values())
 assert load(W/'contact.json')['project']==load(W/'rays.json')['project']==v['sources']['yuhang']['project']
 assert len(load(W/'rays.json')['areas'])==11
 paths=load(W/'input_inventory.json')
 changes=[]
 for name,rec in paths.items():
  if sha(ROOT/name)!=rec['sha256']:changes.append(name)
 assert not changes,changes
 gen={}
 for p in sorted(W.rglob('*')):
  if not p.is_file() or p.name in ['evidence.json'] or '__pycache__' in p.parts:continue
  gen[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
 assert len([n for n in gen if n.endswith('.png')])==164
 assert len([n for n in gen if n.endswith('/walk.json')])==14
 stamp=datetime.now(tz=timezone(timedelta(hours=8))).isoformat()
 ev=dict(worker_id='yard_review',revision='m50',scope='yuhang/inn',criteria=[1,3,4,5],time=stamp,root=ROOT.as_posix(),hash='SHA-256',source=v['sources'],inputs=paths,observations=gen)
 write(W/'evidence.json',ev)
 report=['# 余杭客栈院落 m50 独立审查回执','',f'Codex / yard_review · {stamp} · ai_video_management §741。只签署 yuhang/inn 指定四项。','']
 for k in ('1','3','4','5'):
  x=v['tables']['yuhang/inn']
  report.extend([f'## 第 {k} 项　{x[k]}','',x['basis'+k],x['retest'+k],''])
 report+=['工程和布局指纹、报告与证据见下。未核历史镜头、发行许可及复杂动态动作。','',str(W),'']
 for name in ['independent.md','verdict.json','evidence.json']:
  report.append(f'- {name}　{sha(W/name)}')
 (A/'output.md').write_text('\n'.join(report)+'\n','utf8')
 ev=load(W/'evidence.json')
 for key in ['inputs','observations']:
  for name,rec in ev[key].items():assert sha(ROOT/name)==rec['sha256'],name
 print('verified',len(paths),len(gen))
 for p in [W/'independent.md',W/'verdict.json',W/'evidence.json',A/'output.md']:print(p.name,sha(p))
if __name__=='__main__':freeze()
