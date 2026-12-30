from pathlib import Path
import sys,json,hashlib,re
import yaml
base=Path(sys.argv[1])
def get(p):return json.loads(p.read_bytes())
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(r):
 assert sha(Path(r['path']))==r['sha256'],r
def collect(t):
 if isinstance(t,dict):
  if 'sha256'in t and 'path'in t:yield t
  for k in t.values():yield from collect(k)
 if isinstance(t,list):
  for k in t:yield from collect(k)
for inst,w in [('shuiyue','palace01'),('shuiyue_after','afterpalace01')]:
 d=base/'review'/w
 k=base/'kits/v2'/(inst+'_palace.json')
 kit=get(k)
 r=(d/'report.md').read_text('utf8')
 doc=yaml.safe_load(r.split('---')[1])
 assert doc['worker_id']==w and doc['verdict']=='FAIL' and doc['work_unit_id']==kit['space'] and doc['blockers']
 assert sha(d/'acceptance_v2.json') in r and sha(k) in r and sha(d/'baseline.md') in r
 v=get(d/'acceptance_v2.json')
 assert v['space']==kit['space'] and v['instance']==inst
 assert len(v['items'])==8 and all(set(i)=={'status','depends','issue','evidence','retest'} and i['status'] in {'通过','未通过','待审','证据不足'} and all(i.values()) for i in v['items'])
 refs=list(collect(kit))
 assert [p['path']for p in refs]==get(d/'seen.json')
 for path in re.findall(r'\]\((\.\./[^)]+)\)',r):
  assert (d/path).is_file(),path
 assert len(re.findall(r'\]\((\.\./[^)]+)\)',r))==len(kit['cameras'])*10+len(kit['details'])
 assert kit['project']['sha256'] in (d/'evidence.txt').read_text('utf8')
 assert sha(d/'corner.txt') in (d/'evidence.txt').read_text('utf8')
 if len(sys.argv)>2:
  rec=get(d/'receipt.json');audit=get(d/'audit.json')
  assert audit['inputs']==refs
  assert audit['report']==sha(d/'report.md')
  assert audit['bundle']==sha(d/'bundle.json')
  assert audit['evidence']==sha(d/'evidence.txt')
  assert get(d/'interaction.json')['thread']==get(d/'ticket.json')['thread']==audit['thread']
  for z in collect(rec):verify(z)
  print(w,'receipt',sha(d/'receipt.json'),'signed',audit['report'],'inputs',len(audit['inputs']))
 else:
  for p in refs:verify(p)
  print(w,'checked',len(refs),'items',[i['status'] for i in v['items']],'blockers',len(doc['blockers']))
