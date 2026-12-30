from base53 import *
from copy import deepcopy
edits={
'B01':'醉客一条腿顺门槛向左伸出，靴子挡在来路。',
'B02':'醉客一条腿顺门槛向左伸出，靴子仍挡在逍遥前方，逍遥还没走到靴边。',
'B03':'醉客一条腿顺门槛向左伸出。让观众看清逍遥险些绊到这只靴子，及时收脚。',
'B04':'醉客一条腿仍顺门槛向左伸出。',
'B14':'蹲稳时逍遥揭开白瓷壶的盖子，壶盖留在自己手里。',
'B15':'白瓷壶已揭盖，盖在逍遥手里。说到最后一句时两人共持一壶，尾字落下逍遥才松开壶。',
'B16':'酒剑仙直接从敞开的白瓷壶口喝，壶盖一直在逍遥手里。',
'B17':'白瓷壶仍敞口，盖在逍遥手里。逍遥接稳，酒剑仙才松手。',
'B18':'逍遥把敞口白瓷壶倒过来验空，另一手仍拿着壶盖。',
'B19':'酒剑仙说话时，逍遥把手里的盖子盖回空白瓷壶。'}
assert not list(W.glob('B*/sent.json'))
for name in ['plan.json','scope.json']:
 if not (W/('reviewed-'+name)).exists():shutil.copy2(W/name,W/('reviewed-'+name))
for g in deepcopy(groups):
 k=g['id'];d=W/k
 if k in edits:
  g['shots'][0]['text']+=edits[k]
  t=d/'prompt.txt'; t.write_text(joined(g)+'\n','utf8')
  g.update(promptPath=rel(t),promptSha256=sha(t)); save(d/'manifest.json',g)
save(W/'details.json',edits)
p=read(W/'reviewed-plan.json');p['groups']=[read(W/k/'manifest.json')for k in keys];p['details']=edits;save(plan,p)
x=read(W/'reviewed-scope.json');x.update(hash=sha(plan),details=edits);save(W/'scope.json',x)
print(sha(plan))
