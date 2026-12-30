"""Explicitly reviewed scope only. Creates a review link, never authorizes or submits."""
from core import *
from tools.production_checklist import ProductionChecklist,STATE,PAGE
from tools import video_review as vr
from datetime import datetime
K=H/'conform/review-ready'
scope=read(K/'scope.json')
owner=D.resolve()
c=ProductionChecklist()
state=owner/STATE
source=U/'preview.json'
evidence=read(K/'evidence.json')
manifest=read(source)
assert c.owner(source)==owner and source.as_posix()==scope['source']and sha(source)==scope['sha256']
assert len(scope['groups'])==72 and len(scope['keep'])==8 and not set(scope['groups']).intersection(scope['keep'])
assert sha(state)=='394c9553195e8547d58968aa0008acafa2690de3ba67135a634a02a6901562a3' or read(state)['inputs'].get(source.as_posix())==sha(source)
assert all(sha(Path(n))==v for n,v in read(H/'conform/release.json')['links'].items())
for rec in evidence.values():
 assert all(sha(Path(n))==v for n,v in rec['evidence'].items())
for file in vr.QUEUE.glob('*/review.json'):
 plan=read(file)['plan']
 if plan['owner']!=D.as_posix()or not vr.current(file.parent.name,plan):continue
 if plan['source']==scope['source'] or not (file.parent/'clicked.json').exists():
  raise RuntimeError('已有清单，请先核实 '+str(file.parent))
source_groups={g['id']:g for g in manifest['seedance']['groups']}
assert sum(source_groups[gid]['seconds'] for gid in scope['groups'])==289
assert all(sha(Path(a['path']))==a['sha256']for g in source_groups.values()for a in g['inputs'])
lines={}
for gid in ('M030','M031','M044'):
 g=source_groups[gid]
 assert gid in scope['groups']and '定稿声线，同期收声'in g['suffix']
 assert [x['sha256'] for x in g['inputs']if x['kind']=='audio']==[scope['voice_reference']]
 lines[gid]=dict(text=g['shots'][0]['text'],voice=scope['voice_reference'],instruction=g['suffix'])
notice=K/'sync-speech.json'
if not notice.exists():
 write(notice,dict(at=datetime.now().astimezone().isoformat(),version=sha(source),lines=lines,preview=read(H/'readiness.json')['castLines'],decision='告知三句补录仍未返回、需决定是否免试听直接同期说后，用户要求直接出片。本版按此指令停止等待，三句不作已听记录。其余七句保留原预演版本；本记录不作扣费授权。'))
assert read(notice)['version']==sha(source) and read(notice)['lines']==lines
evidence['audio']=dict(note='用户在明确得知三句未补录后要求直接出片。按该指令豁免 M030、M031、M044 试听，使用同一定稿声线同期说。其余七句已核对当前预演音轨。未将缺音句记为听过。',evidence=[str(notice),str(H/'readiness.json'),str(H/'browser-normal.json'),str(H/'fullbed-asr.json')])
evidence['release']=dict(note='已明确本次为第3集迷宫出林至桃林水声。720p，16:9，保留8镜，拟补72条共289秒。范围已经核对，仍须独立清单授权方可提交。',evidence=[str(K/'scope.json'),str(H/'conform/plan.json'),str(source)])
assert set(evidence)=={x['id']for x in c.spec['items']}
archive=K/'prior-inn070'
if source.as_posix() not in read(state)['inputs']:
 archive.mkdir(exist_ok=True)
 for n in (STATE,PAGE):
  if not (archive/n).exists():shutil.copyfile(owner/n,archive/n)
  assert sha(archive/n)==sha(owner/n)
 assert sha(state)=='394c9553195e8547d58968aa0008acafa2690de3ba67135a634a02a6901562a3'
 inputs=[source,K/'scope.json',K/'evidence.json',notice,H/'conform/plan.json',H/'conform/precut.json',D/'README.md',U/'full.blend',F/'calibration.json',H/'masters/index.json',H/'sound.json',H/'check.json',H/'track.json',H/'screen_order.json',H/'validation.json',H/'composite.json',H/'reopen.json',H/'pairs.json']
 c.bind(owner,[p.as_posix()for p in inputs])
 print('scoped',len(inputs),flush=True)
for key,rec in evidence.items():
 now=read(state);assert now['inputs'].get(source.as_posix())==sha(source)
 if now['items'][key].get('status')!='complete':
  c.complete(owner,key,list(rec['evidence']),'Codex · 荷叶水阵 125 送审核对',rec['note'])
  print('checked',key,flush=True)
c.gate(source)
assert read(state)['inputs'].get(source.as_posix())==sha(source)
for n in (STATE,PAGE):shutil.copyfile(owner/n,K/n)
print('ready',flush=True)
cmd=[sys.executable,'tools/video_review.py',str(source)]
for key,reason in scope['groups'].items():cmd.extend(['--group',key+'='+reason])
subprocess.run(cmd,check=True)

