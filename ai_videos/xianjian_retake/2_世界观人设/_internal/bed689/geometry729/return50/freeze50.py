from compare50 import *
from collections import defaultdict
D=B.parents[2]
S=Path('.audit/adhoc_agents/2026-12-30/xianjian_yi-20261230-095713/spawns/geometry')
root=Path.cwd()
rows={}
def add(path,category,digest=None):
 path=Path(path).resolve();assert path.is_file(),str(path)
 loc=path.relative_to(root).as_posix()
 if loc in rows:
  if digest:assert rows[loc]['sha256']==digest,loc
  return
 h=sha(path)
 if digest:assert h==digest,loc
 rows[loc]=dict(path=loc,sha256=h,size=path.stat().st_size,group=category)
def ref(r,cat):add(r['path'],cat,r['sha256'])
def record():
 v=J(W/'verdict.json');refscope=J(W/'scope50.json')
 assert list(v['tables'])==list(refscope['tables']) and len(v['tables'])==13
 assert all(q[n]=='通过' and q['basis'+n] and q['retest'+n]for q in v['tables'].values()for n in ('2','6'))
 for f in [S/'prompt.md','AGENTS.md','CONVENTIONS.md','.agents/skills/ai-videos-pipeline/SKILL.md',D/'README.md',D/'workflow.json',B.parents[1]/'环境资产并行制作_场景清单与会话模板.md','tools/schemas/environment-spaces.schema.json','tools/schemas/drama-assets.schema.json','tools/schemas/scene-assets.schema.json','tools/agent_memory.py','tools/sync_agent_config.py','tools/check_agent_skills.py','tools/workflow_catalog.py','tools/followup.py']:
  add(f,'委派、判据、工作流与仓库检查')
 for r in refscope['tables'].values():
  for q in r['source'].values():ref(q,'同版整楼和布局')
  ref(r['camera'],'登记机位')
  for q in r['photos']:ref(q,'选用原图')
 assert len(J(W/'photosrefs.json'))==65
 for p,h in J(W/'photosrefs.json').items():add(B/p,'选用原图',h)
 for n in ['selection.json','variants.json','photo729.json']:add(T/n,'选图与摘要')
 data=J(W/'integrity50.json')
 for k,q in v['sources'].items():
  ad=J(W/(k+'_actors50.json'));ap=J(T/(k+'_daylight.json'))
  assert ad['project']==q['project']==ap['project']and ad['layout']==q['layout']==ap['desk']
  for h in ad['inputs'].values():ref(h,'同版作者测量与路径')
  add(T/(k+'_daylight.json'),'同版工程依赖')
  add(T/(k+'_finish.json'),'同版工程依赖',ap['finish'])
  for t,h in ap['packs'].items():add(T/t,'打包模块',h)
  for t,h in ap['programs'].items():add(B/t,'同版工程依赖',h)
  assert not ad['transport']['invalid'] and not ad['transport']['stale']
  for t,h in J(T/(k+'_camera_clearance.json'))['sources'].items():add(T/t,'同版机位路径来源',h)
  ref(data[k]['grid']['file'],'逐面修正后的网格')
  detail=data[k]['grid']['component']
  add(B/detail['program'],'重测程序',detail['script'])
  for n,h in detail['sources'].items():add(B/n,'重测程序',h)
  direct=ad['actors']['branch']['paths']['failedDirect'];ref(direct['file'],'旧线拒收依据')
  add(T/f'traces/leaf741/{k}_combined.json','叶团整盒误报原件')
 for n in ['inn_front','inn_reverse','inn_wide','inn_side','inn_wash','hall_front','kitchen_front']:
  loc=T/'inspection/house_yuhang'
  pf=loc/(n+'.receipt.json');r=J(pf)
  assert r['project']==v['sources']['yuhang']['project']
  add(pf,'同版勘景回执');add(loc/(n+'.jpg'),'同版勘景图',r['image']);add(B/'still729.py','同版勘景程序',r['program'])
 add(Path('Pal98/_capture/pal_rec.exe'),'实机记录器')
 for f in Path('Pal98/_capture/run').iterdir():
  if f.suffix.lower()in ('.mkf','.msg')or f.name.lower()=='word.dat':add(f,'原版运行输入')
 game=J(W/'gamesummary.json')
 assert sum(q['frames']for q in game.values())==617 and sum(q['routes']for q in game.values())==30
 for n in game:
  g=J(W/f'game/{n}.json')
  add(B/g['source'],'原版定位参考')
  add(D/g['checkpoint'],'只读临时存档来源',g['sha'])
  for z in g['routes']:
   path=W/'game'/z['route']
   for row in J(path/'walk.json'):add(path/row['frame'],'独立复玩有效原帧',row['sha256'])
 for p in ('walk','pole','scout690','body691','actors692','pathsAll729','paths729','branch741','travel698','through','gallery694','state695','fabric729','anchor698','motion729'):
  if (B/(p+'.py')).exists():add(B/(p+'.py'),'采集与测量程序')
 old=J(W/'prior.json');assert not old['stale']
 for n in ['manifest','report','verdict']:ref(old[n],'前版审查原件')
 for q in old['bound']:ref(q,'前版同形范围及复核输入')
 for q in J(G/'evidence.json')['files']:
  pp=Path(q['path'])
  if pp.parent.resolve()==B and pp.suffix=='.py' and pp.is_file() and sha(pp)==q['sha256']:ref(q,'前版测量所用程序')
 for f in W.rglob('*'):
  if f.is_file() and f.name not in ('evidence.json','independent.md') and '__pycache__'not in f.parts:
   add(f,'本轮独立证据及复查日志')
 snap=[dict(q,extract=doc(W/'registryCheck50.json'))for q in [v['source']for v in J(W/'registryCheck50.json').values()]]
 snap.append(dict(refscope['source'],extract=doc(W/'scope50.json')))
 # 共享登记与汇总表可另行更新，固定在审查当时摘录和输入摘要上。
 proofs=[rows[p]for p in sorted(rows)]
 ev=dict(revision='m50',worker_id='geometry',algorithm='SHA-256',root='repository',scope=[2,6],sources=v['sources'],count=len(rows),files=proofs,snapshots=snap,environment=dict(engine='Blender 5.2.3 LTS',exe='C:/Program Files/Blender Foundation/Blender 5.2/blender.exe',sha256=sha(Path('C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'))),note='files 为仓库根目录相对路径。共享登记及验收汇总按 snapshots 中审查时的指纹和摘录核对。失败采集、旧线、旧整盒测量和替代前日志均保留，不作通过依据。清单不自签，报告与回执另行记录指纹。')
 save('evidence.json',ev);print('evidence',len(proofs),sha(W/'evidence.json'))
 return ev
if __name__=='__main__':
 ev=record()
 template=W/'analysis50.md'
 if template.exists():
  q=J(W/'verdict.json')
  text=template.read_text('utf-8-sig').replace('{manifest}',sha(W/'evidence.json')).replace('{count}',str(ev['count'])).replace('{verdict}',sha(W/'verdict.json'))
  cells=[]
  for key,item in q['tables'].items():
   cells.append('### '+key+'\n\n'+ '\n\n'.join('**第 '+n+' 项 '+item[n]+'**　'+item['basis'+n]+item['retest'+n]for n in ('2','6')))
  text=text.replace('{cells}','\n\n'.join(cells))
  (W/'independent.md').write_text(text.strip()+'\n','utf8')
  for f in ['verdict.json','evidence.json','independent.md']:print(f,sha(W/f))
  for name in ['verdict.json','integrity50.json','analysis50.md']:
   assert any(r['path']==(W/name).relative_to(root).as_posix()and r['sha256']==sha(W/name) for r in ev['files'])
  assert text.count('**第 2 项 通过**')==text.count('**第 6 项 通过**')==13
  intro='余杭客栈 m50 独立复核完成。常态 11 表、战后 2 表的第 2、6 项共 26 格通过，限报告记录的静态站位、开度和小型机位。远巷须绕樟树，贴炉横行和斜穿暗板的路径不可用。未验连续动作、承重或其他分项。'
  dest='报告与逐件清单位于 2_世界观人设/_internal/bed689/geometry729/return50/。'
  end='\n'.join('- '+n+'　'+sha(W/n)for n in ['independent.md','evidence.json','verdict.json'])
  (S/'output.md').write_text(intro+'\n\n'+dest+'\n\n'+end+'\n','utf8')
  print((S/'output.md').read_text('utf8'))

