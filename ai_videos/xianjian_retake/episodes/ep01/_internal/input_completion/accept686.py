from base import *
from tools import asset_registry as ar
p=d/'_internal/asset_acceptance.json'
old=sha(p);src=sha(regpath)
r=ar.registry(d);audit=read(p)
assert len(audit['environments'])==len(r.environments)
count=0
for item in audit['environments']:
 h=r.environments[item['id']]
 for v in [item,*item.get('variants',[])]:
  state=h.select(v['instance'])
  assert state.status=='pending' and state.gaps()
  v.update(fingerprint=ar.fingerprint(state),gaps=state.gaps(),complete=False)
  count+=1
assert count==101
audit['registrySha256']=src
assert sha(p)==old and sha(regpath)==src
save(p,audit)
print(len(r.assets),count,src[:8])

