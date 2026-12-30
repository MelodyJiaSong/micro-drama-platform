from base import *
from tools.production_checklist import ProductionChecklist,STATE,PAGE
from tools import video_review as vr
from datetime import datetime
import urllib.request,re
K=H/'conform/review-ready';c=ProductionChecklist();owner=D.resolve()
state=owner/STATE;source=Z/'preview.json';d=read(source);scope=read(F/'scope.json')
assert sha(source)==scope['sha256']==read(F/'guard.json')['source']==read(F/'inspection.json')['source']
assert c.owner(source)==owner
assert sha(state)=='7d09f61153ea44845080260516e73279c190807c1d3d2d7bf5103a82b92a94a8' or read(state)['inputs'].get(source.as_posix())==sha(source)
assert all(sha(f['path'])==f['sha256'] for g in d['seedance']['groups']for f in g['inputs'])
assert read(F/'served.json')==[f['sha256']for g in d['seedance']['groups']for f in g['inputs']]
b=read(F/'browser.json');assert b['groups']==80 and '127'in b['nav'][0] and not b['missed']and not b['errors']and b['master']==sha(d['video'])and b['pair']==sha(d['pairedPreview']['path'])
assert len(read(F/'pairs.json'))==30
assert sha(P/'full.blend')==read(Z/'_internal/calibration.json')['layoutSha256']
old=vr.load(scope['prior'])['plan']
assert not (vr.QUEUE/scope['prior']/'clicked.json').exists()
ev=read(K/'evidence.json')
for item in ev.values():
 for f,h in item['evidence'].items():assert sha(f)==h,f
 item['evidence']=list(item['evidence'])
def item(k,n,files):
 ev[k]=dict(note=n,evidence=[Path(i).as_posix()for i in files])
item('filming','沿用125已审镜序、明确支撑和全部叙事节拍。复查上台、换叶、最后一锤、单格闪动、柱路和反打。色块只标位置。80镜已绑定同一布景和逐镜相机。',[F/'inspection.json',F/'measure.json',F/'browser.json',H/'reopen.json',Z/'_internal/calibration.json'])
item('assets','80镜先放环境外观定稿，独立空景和位置图只管空间。80个缺图负例与80个伪装替换均被拦截。独立看图后修正台座、反打、花树遮挡和水线。质感、脚底及走位仍须回片验证。',[F/'observer-a.json',F/'observer-b.json',F/'inspection.json',F/'guard.json',F/'served.json',F/'pairs.json',Z/'_internal/appearance.json',F/'takes.jpg'])
ev['audience']['note']+=' 本次沿用相同画面时间线、对白和动作，仅更新送模参考、空间说明及外观要求。独立看图另见资产项。'
item('audio','原预演音轨、定稿声线和对白内容不变。原放行豁免 M030、M031、M044 试听，保留同期说，不将缺音句记为听过。其余七句沿用原预演核对结果。',[K/'sync-speech.json',H/'readiness.json',H/'browser-normal.json',H/'fullbed-asr.json',H/'check.json'])
item('release','范围只到桃林。保留八镜，另十六条不合格回片重拍，五十六条未成片。720p，共72条289秒，估算5780积分。这里只核对范围，不作提交授权。',[source,F/'scope.json',W/'remaining/scope.json',F/'takes.jpg',H/'conform/plan.json'])
assert set(ev)=={x['id']for x in c.spec['items']}
dump(F/'evidence.json',ev)
if not read(state)['inputs'].get(source.as_posix()):
 assert old['checklist']==sha(state)
 for n in (STATE,PAGE):
  dest=F/'prior125'/n;dest.parent.mkdir(exist_ok=True)
  if not dest.exists():shutil.copyfile(owner/n,dest)
  assert sha(dest)==sha(owner/n)
 inputs=[source,F/'evidence.json',F/'scope.json',F/'inspection.json',F/'guard.json',F/'observer-b.json',K/'sync-speech.json',H/'conform/plan.json',D/'README.md',P/'full.blend',Z/'_internal/calibration.json',Z/'_internal/appearance.json',Z/'_internal/wide.png',H/'sound.json',H/'check.json',H/'track.json',H/'validation.json',H/'reopen.json',F/'pairs.json',F/'served.json',F/'browser.json']
 inputs+=list(dict.fromkeys(Path(x['path']) for x in read(Z/'_internal/appearance.json').values()))
 assert sha(state)==old['checklist']
 c.bind(owner,[p.as_posix()for p in inputs]);print('bound',len(inputs),flush=True)
for key,rec in ev.items():
 assert read(state)['inputs'][source.as_posix()]==sha(source)
 if read(state)['items'][key]['status']!='complete':
  c.complete(owner,key,rec['evidence'],'Codex · 127 逐镜清单复核',rec['note'])
  print('checked',key,flush=True)
c.gate(source)
assert old['checklist']!=sha(state)
for n in (STATE,PAGE):shutil.copyfile(owner/n,F/n)
record=F/'ledger.json'
if not record.exists():
 for f in vr.QUEUE.glob('*/review.json'):
  plan=read(f)['plan']
  if plan['source']==source.as_posix()and vr.current(f.parent.name,plan):raise RuntimeError('existing '+f.parent.name)
 cmd=[sys.executable,'tools/video_review.py',str(source)]
 for k,why in scope['groups'].items():cmd.extend(['--group',k+'='+why])
 result=sp.run(cmd,text=True,encoding='utf8',capture_output=True)
 if result.returncode:raise RuntimeError(result.stderr[-540:]+result.stdout[-240:])
 url=re.search('http://127.0.0.1:8766/video-review/[a-f0-9]{32}',result.stdout)[0]
 batch=url.split('/')[-1];rec=vr.load(batch);plan=rec['plan']
 assert set(r['group']for r in plan['rows'])==set(scope['groups'])
 assert vr.current(batch,plan) and not (vr.QUEUE/batch/'clicked.json').is_file()
 dump(record,dict(url=url,created=rec['created'],digest=vr.fingerprint(rec),source=plan['source_hash'],seconds=sum(z['seconds']for z in plan['rows']),groups=len(plan['rows']),inputs=sum(len(z['inputs'])for z in plan['rows'])))
data=read(record);print(data,flush=True)
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(data['url'],timeout=90) as r:
 html=r.read().decode('utf8')
 assert r.status==200 and all(x in html for x in scope['groups'])
 assert data['source']==sha(source)
 print(r.status,len(html),'所有组可见',flush=True)

