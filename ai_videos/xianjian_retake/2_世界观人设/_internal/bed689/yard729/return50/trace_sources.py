from pathlib import Path
import hashlib,json,sys,math
W=Path(__file__).resolve().parent;B=W.parents[1];D=B.parents[2];ROOT=D.parents[1]
A=ROOT/'.audit/adhoc_agents/2026-12-30/xianjian_yi-20261230-095713/spawns/yard_review'
def load(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),'utf-8')
def ident(m):
 return {tag:{'project':sha(m/(tag+'_689.blend')),'layout':sha(m/(tag+'_layout.json'))}for tag in ['yuhang','yuhang_after']}
def archive():
 current=ident(B/'m50');old=ident(B/'m46')
 extra={}
 verified=[]
 for reg in [W/'inputs.json',B/'yard729/sprite_check.json',B/'yard729/return46/frozen_r1.json',B/'yard729/return46/proof.json']:
  x=load(reg)
  if reg.name=='sprite_check.json':x=x['source']
  if reg.name=='proof.json':x=x['inputs']
  for s,h in x.items():
   p=Path(s)
   if not p.exists(): verified.append([s,h,'missing']);continue
   check=sha(p)
   if check!=h:verified.append([s,h,check])
   extra[p]='历史来源核对' if reg.name!='inputs.json' else '本次复玩'
 print('history',len(extra),len(verified),verified[:3])
 for f in ['AGENTS.md','CONVENTIONS.md','.agents/skills/ai-videos-pipeline/SKILL.md','.agents/skills/ai-videos-self-check/SKILL.md','tools/schemas/environment-spaces.schema.json','tools/schemas/drama-assets.schema.json']:extra[ROOT/f]='工作约定或范围'
 for f in ['README.md','workflow.json','2_世界观人设/环境资产并行制作_场景清单与会话模板.md','_internal/environment_spaces.json','_internal/asset_registry.json','_internal/environment_surveys.json']:extra[D/f]='项目与登记边界，只作当时快照'
 extra[A/'prompt.md']='任务说明'
 extra[ROOT/'Pal98/_capture/codec.dll']='本机既有游戏贴图解码'
 extra[B/'streets729.py']='街巷图定向及拍摄设置，只读'
 extra[B/'yard729proof.py']='院内补图相机与开合状态，只读'
 extra[B/'m50/yuhang_court729.json']='院落补图锚点'
 for f in ['yard729/replay.py','yard729/return46/open_m46.py','yard729/return46/proof.py','yard729/return46/route.py','yard729/return46/proof.json','yard729/return46/frozen_r1.json','yard729/check_sprites.py','yard729/events.py','m50/v2/acceptance.json','m50/selection.json','m46/selection.json','m50/photo729.json','m50/yuhang_after_court729.json','m50/yuhang_state.json']:
  extra[B/f]='研究方法及版本依据'
 for t in current:
  for s in ['_689.blend','_layout.json','_actor_branch.json','_actor_inn.json','_daylight.json','_finish.json','_sweep729.json']:
   p=B/'m50'/(t+s);extra[p]='本版实物与依赖'
   if s=='_daylight.json':
    data=load(p)
    assert data['project']==current[t]['project']
    for script,h in data.get('programs',{}).items():
     scriptpath=(B/script)
     if scriptpath.exists() and sha(scriptpath)==h:extra[scriptpath]='制作程序摘要对应'
  for s in ['_689.blend','_layout.json']:extra[B/'m46'/(t+s)]='前版实物与依赖'
 for t in ['m46','m50']:extra[B/t/'yuhang_innviews.json']='相机记录'
 for file in load(B/'m50/selection.json')['inn']:extra[B/file]='本版五向定装'
 image_index=load(W/'light.json')
 gallery={}
 for k,o in image_index.items():
  if k.startswith('photo/'):continue
  im,rc=Path(o['source']),Path(o['receipt']); extra[im]='同版工程对照' if k.startswith('m50/') else '旧图仅供比较'
  extra[rc]='工程对照回执'
  rec=load(rc)
  pf=(current if k.startswith('m50/') else old)['yuhang']['project']
  row=dict(project=rec.get('project')==pf,sha=rec.get('image')==sha(im),view=o.get('view_match'),receipt=rc.relative_to(ROOT).as_posix())
  if k.startswith('m50/') and isinstance(rec.get('source'),str):
   source='m50/yuhang_court729.json' if 'court_' in k else 'm50/yuhang_daylight.json'
   row['source_digest']=rec['source']==sha(B/source)
  if k.startswith('m50/') and 'court_' in k:row['program_match']=rec['program']==sha(B/'yard729proof.py')
  if k.startswith('m50/') and 'streets_' in k:row['program_match']=rec['program']==sha(B/'streets729.py')
  if 'source' in rec and 'atlas_' in k:
   row['atlas_sources']={}
   for file,h in rec['source'].items():
    p=B/k.split('/')[0]/file
    row['atlas_sources'][file]=sha(p)==h; extra[p]='截面图直接来源'
  gallery[k]=row
  if not row['project']or not row['sha']or row['view'] is False:print('review receipt',k,row)
 print('gallery',len(gallery))
 # Specific rules excerpt for later comparison if the live v2 ledger changes.
 t=load(B/'m50/v2/acceptance.json')['tables']['yuhang/inn']
 selected={k:t[k]for k in ['card','instance','version','photos','cameras','poses','anchors','history','research']}
 selected['dimensions']=[{a:r[a]for a in ['id','name','criterion','weight','dependsOn']}for r in t['dimensions']if r['id'] in [1,3,4,5]]
 write(W/'basis.json',selected)
 write(W/'control.json',dict(revision='m50',sources=current,older=old,history_drift=verified,gallery=gallery))
 paths={p.relative_to(ROOT).as_posix():{'sha256':sha(p),'role':role}for p,role in sorted(extra.items())}
 write(W/'input_inventory.json',paths)
 print(len(paths),'items')
if __name__=='__main__':archive()
