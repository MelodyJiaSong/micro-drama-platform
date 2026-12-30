from pathlib import Path
p=Path(__file__).parent
f=p/'base53.py'
s=f.read_text('utf-8-sig').replace("def prep():",'''reviewed=groups
groups=read(plan)['groups']
assert sha(plan)=='8cc9f14d235fd8442bc39483f6293eb0b07174b6cf77c408b7a2adbe45d2eb22'
def prep():
 from copy import deepcopy
 for g0,g in zip(reviewed,groups):
  k=g0['id']
  expected=deepcopy(g0)
  if k in read(plan)['details']:
   expected['shots'][0]['text']+=read(plan)['details'][k]
   expected.update(promptPath=rel(W/k/'prompt.txt'),promptSha256=sha(W/k/'prompt.txt'))
  assert expected==g and sha(g0['promptPath'])==g0['promptSha256']
''').replace("groups=groups)","groups=groups,details=read(W/'details.json'))").replace("source=P['source'],only=","source=P['source'],details=read(W/'details.json'),only=")
f.write_text(s,'utf8')
f=p/'gate53.py'
s=f.read_text('utf-8-sig').replace("ad/'output.md'","ad/'final.md'").replace('assert sha(A) in','assert sha(plan)in evidence.read_text("utf-8-sig").lower()and sha(A) in').replace('[plan,scope,evidence,proof',"[plan,scope,evidence,ad/'output.md',proof")
f.write_text(s,'utf8')
