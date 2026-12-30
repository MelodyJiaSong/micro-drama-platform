from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,collections,sys
from view50 import measure
R=Path(__file__).resolve().parent;O=R.parent;B=O.parent;M=B/'m50';P=B.parents[2]
W=Path.cwd();A=W/'.audit/adhoc_agents/2026-12-30/xianjian_yi-20261230-095713/spawns/interiors'
G=P/'0_research/game_capture/_internal/_internal/s020_s119'
def J(p):return json.loads(p.read_text('utf8'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
def repo(f):return f.resolve().relative_to(W).as_posix()
def write(p,obj):
 with p.open('x',encoding='utf8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=1)
def check():
 checked=J(R/'checked.json')
 v=J(R/'verdict.json')
 assert v['sources']==checked['states'],checked['states']
 assert set(v['tables'])==set(checked['rooms']) and len(v['tables'])==12
 statuses=collections.Counter()
 for k,t in v['tables'].items():
  assert len(t)==12
  for i in '1345':
   assert t[i] in ('通过','未通过','待审','证据不足') and len(t['basis'+i])>10 and len(t['retest'+i])>10
   statuses[t[i]]+=1
 assert statuses=={'通过':20,'未通过':26,'证据不足':2},statuses
 print(statuses,flush=True)
 d=J(R/'viewcheck.json');z=checked['rooms']
 extra=[]
 for room in ['hall','loft','kitchen','lower','annex']:
  f=M/'inspection/house_yuhang'/(room+'_reverse.jpg')
  receipt=f.with_suffix('.receipt.json')
  val=J(receipt)
  p=measure(f)
  assert val['project']==v['sources']['yuhang']['project'] and val['image']==p['sha256']
  assert val['view']==J(M/'yuhang_layout.json')[room]['views']['reverse']
  assert val['camera']==J(R/'yuhang_actual.json')['cameras'][room]['reverse']['id']
  d['yuhang_'+room]['reverse']['inspection']=p
  extra.extend([f,receipt])
 live=J(M/'v2/acceptance.json')
 assert set(v['tables']).issubset(live['tables'])
 assert sum(q['fixtureCount'] for q in z.values())==241
 assert all(not(q['changedAnchorXYZ'] or q['changedBBoxes'])for q in z.values())
 inputs={Path(x).resolve() for x in checked['sources'] if not Path(x).resolve().is_relative_to(R)}
 inputs.update(extra)
 for k,vv in v['sources'].items():
  assert sha(M/(k+'_689.blend'))==vv['project'] and sha(M/(k+'_layout.json'))==vv['layout']
  assert live['projects'][k]['project']['sha256']==vv['project'] and live['projects'][k]['layout']['sha256']==vv['layout']
 deps=[W/'AGENTS.md',W/'CONVENTIONS.md',A/'prompt.md',W/'.agents/skills/ai-videos-pipeline/SKILL.md',P/'README.md',P/'workflow.json',P/'2_世界观人设/环境资产并行制作_场景清单与会话模板.md']
 deps+=[P/'_internal'/f'{stem}.json'for stem in ['asset_registry','environment_spaces','environment_surveys']]
 deps+=[W/'tools/schemas'/f'{stem}.schema.json'for stem in ['drama-assets','environment-spaces','environment-review']]
 deps+=[B/f'{stem}.py'for stem in ['walk','scout690','pole']]
 deps+=[O/f for f in ['independent.md','reference.json','replay.py','manifest.json','verified.json']]
 deps+=[B/'hallfinalafter01/independent.md']
 deps+=[M/f for f in ['selection.json','variants.json','photo729.json','v2/acceptance.json','yuhang_envelopes.json','yuhang_fabric.json','yuhang_hallviews.json','bed_module689.blend','store_module689.blend']]
 deps+=[G/'ch23'/f'before{i}.rpg'for i in (361,398,405,408,412,414,419)]
 deps+=[G/k/'visits.jsonl' for k in ('ch20b','ch21','ch23')]
 exe=W/'Pal98/_capture/pal_rec.exe'
 deps+=[exe]+[p for p in (exe.parent/'run').iterdir()if p.suffix.lower() in ('.mkf','.msg')or p.name.lower()=='word.dat']
 print('absent', [repo(f)for f in deps if not f.exists()],flush=True)
 inputs.update(f.resolve()for f in deps if f.is_file())
 print('dirs',[(g.name,len(list(g.glob('*.jpg'))))for g in (M/'inspection').iterdir() if g.is_dir()],flush=True)
 pairs={};seen=0
 for name,room in z.items():
  q=d[name.replace('/','_')]
  poses={}
  for a,record in q.items():
   orig=record['photo'];sur=record.get('inspection')
   assert sha(B/orig['path'])==orig['sha256']
   assert (B/orig['path']).resolve() in inputs
   if sur:
    seen+=1
    vpath=B/sur['path']
    assert vpath in inputs and sha(vpath)==sur['sha256']
    rec=vpath.with_suffix('.receipt.json')
    assert rec in inputs and J(rec)['image']==sur['sha256']
   poses[a]=dict(photo=repo(B/orig['path']),id=orig['id'],camera=room['views'][a]['camera'],inspection=repo(vpath) if sur else None,receipt=repo(rec) if sur else None,referenceLuma=orig['p5_50_95'],inspectionLuma=sur and sur['p5_50_95'],referenceLt10=orig['lt10'],inspectionLt10=sur and sur['lt10'])
  pairs[name]=dict(views=poses,poses=room['poses'],anchors=room['fixtureCount'],changedPhotos=room['changedPhotos'])
 assert seen==25,seen
 print('views',seen,'project heads',v['sources'],flush=True)
 print('files',len(inputs),flush=True)
 return v,statuses,pairs,inputs
def rows(entries):
 return [dict(path=repo(f),bytes=f.stat().st_size,sha256=sha(f))for f in sorted(entries)]
if __name__=='__main__':
 v,statuses,pairs,inputs=check()
 if 'freeze' in sys.argv:
  fixed=R/'evidence.json'
  assert not fixed.exists()
  assert (R/'independent.md').is_file()
  outputs=[f for f in R.rglob('*') if f.is_file() and f!=fixed]
  manifest=dict(revision='m50',worker_id='interiors',utc=datetime.now(timezone.utc).isoformat(),basis='仓库根目录相对路径。候选工程和布局逐一校验。共用登记表取签署时快照，不以其后续变动代替工程判定。本人新证据包含逐帧和签署结论，本清单自身与审计回执指纹另存。',sources=v['sources'],counts=statuses,tableEvidence=pairs,inputs=rows(inputs),evidence=rows(outputs))
  write(fixed,manifest)
  read=J(fixed)
  files=read['inputs']+read['evidence']
  assert len({x['path'] for x in files})==len(files)
  assert all(sha(W/x['path'])==x['sha256'] for x in files)
  print('verified',len(read['inputs']),len(read['evidence']),len(files),flush=True)
  for k in ['independent.md','verdict.json','evidence.json']:print(k,sha(R/k),flush=True)
