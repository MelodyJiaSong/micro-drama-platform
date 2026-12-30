from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n',encoding='utf-8',newline='\n')
kitpath=root/'kits/v2'/f"{os.environ['KIT_NAME']}.json"
import re,yaml,collections
from types import SimpleNamespace
sys.path.insert(0,str(Path.cwd()))
from tools import environment_review as er
k=read(kitpath)
def doc(f):return (mine/f).read_text(encoding='utf8')
def filesha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
r=doc('report.md')
raw=doc('evidence.txt')
seen=read(mine/'seen.json')
assert len(seen)==len(set(seen)) and all(isinstance(p,str) and (not Path(p).is_absolute()) and Path(p).is_file() for p in seen)
assert all(Path(p).resolve().is_relative_to(proj.resolve()) for p in seen)
assert all('/review/' not in p or '/review/mercy02/' in p for p in seen)
assert all(Path(p).suffix.lower() not in ('.mkv','.mp4','.mov','.avi','.wav','.mp3')for p in seen)
assert not r.startswith('\ufeff')
mt=re.fullmatch(r'---\s*\n(.+?)\n---\s*\n(.+)',r.strip(),flags=re.S)
head=yaml.safe_load(mt[1])
keys={'status':'complete','level':'environment','role':'validator','stage':3,'work_unit_id':'mercy','worker_id':'mercy02','verdict':'FAIL'}
assert all(head[q]==v for q,v in keys.items())
assert isinstance(head['blockers'],list)and [s[0]for s in head['blockers']]==list('1345')
assert sha(mine/'acceptance_v2.json') in r and sha(mine/'acceptance_v2.json') in raw
assert k['project']['sha256'] in raw and k['project']['sha256'] in r
assert sha(mine/'baseline.md')==read(mine/'journal.json')['baseline']
assert raw.count(k['project']['sha256'])>=2
a=read(mine/'acceptance_v2.json')
assert set(a)=={'space','instance','items'} and a['space']==a['instance']=='mercy'
assert [q['status']for q in a['items']]==['未通过','待审','未通过','未通过','未通过','通过','通过','通过']
assert all(set(q)=={'status','evidence','issue','retest','depends'} and all(isinstance(t,str)and t.strip() for t in q.values())for q in a['items'])
assert not any(s in r for s in ('待填','[替换','TODO','{sha','{ticket','{ah}','；'))
for f in ('browser.json','zoom.json','inventory.json','geometry.json','poses.json','support.json','contact.json','appearance.json','registry.json','crosscheck.json','inputs.json','seen.json','source_frames.json'):
 assert sha(mine/f)in raw,f
assert all(sha(p) in raw for p in (mine/'verify_inputs.py',mine/'registry_check.py',mine/'measure.py',mine/'support.py'))
assert (mine/'report.md').read_bytes().startswith(b'---\n')
for seq in (1,2):
 p=mine/f'route{seq}/walk.json'
 keys=er.check_walk(proj,er.File(path=rel(p),sha256=sha(p)))
 assert list(keys)==read(mine/f'route{seq}/request.json')['keys']
 assert all(rel(mine/f'route{seq}'/s['frame'])in seen for s in read(p))
assert len([p for p in seen if p.endswith('.blend')])==1
assert sum(p.endswith(('.png','.jpg'))for p in seen)==119
for f in read(mine/'inputs.json')['files']:
 assert f['path']in seen and f['actual']==f['sha256']
preshas={v['path']:v['sha256']for v in read(mine/'inputs.json')['files']}
preshas.update({rel(kitpath):'6b818ce89a124ef9a566cbe55d4cad4e23c5f136816800a06420e44289309a19',rel(root/'votive09/mercy_scout.json'):'a690b572e41445147b9e8cb162bc91a3e07603506057684a735f3dff751131b1',rel(root/'votive09/mercy_anchors.json'):'d68f92185d941ae2755ab5999d63b703064af1075d954a7bf87e38e521489e91'})
assert all(filesha(p)==h for p,h in preshas.items())
print('YAML + 8 items + 2 routes + 22 kit files + dependency hashes verified',len(seen),flush=True)
if '--receipt' in sys.argv:
 rec=read(mine/'receipt.json')
 assert set(rec)=={'audit','interaction','report','routes'}
 for d in [rec['audit'],rec['interaction'],rec['report'],*rec['routes']]:
  assert Path(d['path']).resolve().is_relative_to(mine) and filesha(d['path'])==d['sha256']
 audit=read(mine/'audit.json')
 trace=read(mine/'interaction.json')
 t=read(mine/'ticket.json')
 assert audit['identity']==t['identity']=='mercy'
 assert trace['independent']and trace['thread']==audit['thread']==t['thread']==os.environ['CODEX_THREAD_ID']
 assert trace['baseline']==sha(mine/'baseline.md')
 assert [s['turn']for s in trace['turns']]==list('012345')
 assert trace['report']==audit['report']==sha(mine/'report.md')
 assert audit['bundle']==sha(mine/'bundle.json') and audit['evidence']==sha(mine/'evidence.txt')
 assert len(rec['routes'])==2 and audit['walks']==[q['sha256']for q in rec['routes']]
 assert [d['path'] for d in audit['inputs']]==seen and read(mine/'bundle.json')==[[str(i),p]for i,p in enumerate(seen)]
 assert all(filesha(d['path'])==d['sha256']for d in audit['inputs'])
 er.check_interaction(trace,SimpleNamespace(report=er.File.model_validate(rec['report'])))
 print('audit / interaction / bundle / report / routes / all audited inputs match')
 print('receipt sha256',sha(mine/'receipt.json'))
 print('acceptance sha256',sha(mine/'acceptance_v2.json'))
 print(json.dumps(rec,ensure_ascii=False,indent=2))
else:
 assert not any((mine/n).exists()for n in ['receipt.json','audit.json','interaction.json','bundle.json'])
 print(r[:1000])
 print(r[-1080:])
 print('READY_FOR_CLOSE')

