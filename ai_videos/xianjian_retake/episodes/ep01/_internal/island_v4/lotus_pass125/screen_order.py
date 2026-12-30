"""Only applies to this approved text and its handoffs. Reject new wording for re-review, no inference on unrelated projects."""
from core import *
from validate import prompt
rules={
 '莲子先被认出再收妥':[(30,'摊在掌心'),(30,'「雪莲子！」'),(31,'看着掌心'),(31,'「婶婶，等我回来。」'),(31,'收进右胯布包')],
 '先停锤看清再开口':[(41,'举起破天锤'),(42,'收住锤'),(43,'白石观音'),(44,'面对画面右侧的玉像'),(44,'短锤垂到身侧'),(44,'「是菩萨！可不能砸。」')],
 '先碎再探路':[(46,'撞上第四尊'),(46,'倒成一堆碎石'),(47,'走到台沿'),(48,'第五尊仍然完好'),(48,'深水'),(48,'转身'),(49,'乘上原来的褐叶')],
 '同一只木箱且取物只有一次':[(58,'箱盖尚未打开'),(58,'挑开柱顶的小木箱'),(59,'箱盖已翻'),(59,'从箱底捏起'),(59,'五张朱砂灵符'),(60,'五张符一起塞入腰间布包'),(60,'小木箱敞着，留在柱顶')],
 '锤头锤柄均不可恢复':[(64,'锤面击实石膝'),(64,'铁质锤首碎成多块'),(64,'铜箍迸开'),(64,'木柄一并碎'),(65,'只剩散碎残片'),(66,'右手已经空了')],
 '同一块砖在踩下后才触发':[(67,'忽然闪了一点白光'),(68,'又暗下去'),(68,'再次亮起'),(69,'跨上青叶'),(70,'踩上石台边缘'),(71,'靴底压实西北那块闪白光的砖'),(71,'白光熄灭'),(71,'金色十字才沿缝亮起'),(71,'褐叶褪灰消隐'),(72,'第一根灰白石柱上升'),(73,'第二根接着升起')],
 '读碑反应':[(78,'默读，不出声'),(79,'念出声'),(79,'向前迈出一步'),(79,'一阵水响'),(79,'收住脚步')]
}
def inspect(lines):
 issues={}
 for k,steps in rules.items():
  prev=(0,0)
  for n,x in steps:
   z=lines[n-1].find(x)
   if z<0 or (n,z)<=prev or lines[n-1].count(x)!=1:
    issues[k]=(n,x);break
   prev=(n,z)
 return issues
data=read(U/'preview.json')
gs=data['seedance']['groups']
texts=[Path(g['promptPath']).read_text('utf8').split(g['prefix']+'\n')[1].split('\n'+g['suffix'])[0]for g in gs]
assert texts==[g['shots'][0]['text']for g in gs]
assert not inspect(texts), inspect(texts)
probes=[]
for label,steps in rules.items():
 for n,x in steps:
  alt=list(texts);alt[n-1]=alt[n-1].replace(x,'')
  fault=inspect(alt)
  assert label in fault
  probes.append([n,label,'omitted',x])
 for (a,u),(b,v) in zip(steps,steps[1:]):
  if a!=b:continue
  alt=list(texts);alt[a-1]=alt[a-1].replace(u,'***').replace(v,u).replace('***',v)
  assert label in inspect(alt)
  probes.append([a,label,'reversed',u,v])
assert not prompt(gs)
prior=read(U.with_name('ep03_lotus_verify124')/'preview.json')
old=inspect([g['shots'][0]['text']for g in prior['seedance']['groups']])
assert '同一块砖在踩下后才触发' in old
write(H/'screen_order.json',dict(source=sha(U/'preview.json'),checks=rules,mutations=probes,actual=[],before=old))
print(len(rules),'chains',len(probes),'mutations',str(old)[:125])

