from innbase import *
from rev2 import defs
pd=read(park(pp)) if False else read(pp)
save(d/'pre_s3.json',pd) if not(d/'pre_s3.json').exists() else None
for sc in pd['content']['scenes'][2:6]:
 for j in sc['groups']+sc['shots']:
  if any(r['key']==defs[1]['key']for r in j['refs']):continue
  for n,r in enumerate(j['refs']):
   if r['key']==defs[0]['key']and r['kind']=='image':
    j['refs'][n:n+1]=copy.deepcopy(defs)
    a=chr(96);rr='、'.join(a+v['key']+'=>@'+a for v in j['refs'])
    j['text']=re.sub('参考：[^\n]+','参考：'+rr,j['text']).replace('真人电影。','真人电影。伙计的脸按近照，体格与服饰按全身图，米白店巾搭右肩。')
    assert not shot_pack.model_problems(j,'seedance2.5'),(j['id'],shot_pack.model_problems(j,'seedance2.5'))
    break
assert read(pp)in (pd,read(d/'pre_s3.json'))
save(pp,pd)
