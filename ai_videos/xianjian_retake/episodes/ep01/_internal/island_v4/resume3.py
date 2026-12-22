from send import *
shoot.work=run11;shoot.groups=keys;shoot.pack=pack6;shoot.auth=auth;shoot.scope=read(run11/'scope.json')
log=(I/'send1.log').read_text('utf16')
again=[]
for k in keys:
 p=shoot.ledger(k)
 if not p.exists():continue
 j=read(p)
 if j['status']=='check' and k+' 上传阶段失败（不扣费），重试 3/3' in log:
  assert sha(run11/'ready.json')==sha(drama/'production_checklist.json')
  assert not list((pack6(k).parent/'renders/.pending').glob('*.json'))
  shoot.guard(k);q=run11/'not_accepted'/p.name;q.parent.mkdir(exist_ok=True);assert not q.exists()
  p.rename(q);again.append(k)
print('confirmed upload failures',again,flush=True)
if again:shoot.main(again)
