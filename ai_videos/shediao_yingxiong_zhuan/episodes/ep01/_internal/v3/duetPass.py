"""第一集处于剪辑迭代的两条独立成像，不重写初剪。工作目录内的试色不能替代用户审片。"""
import sys
from pathlib import Path
from finishDuet import f0,f1,V,tl,get,verify,using,load_pick,record,sha,filterset
def stage(m,q,v):
 assert v.isalnum()and m in ('film','python')
 out=(f0 if m=='film'else f1)/'final'/v/f"{q['n']:03d}_{q['sid']}"
 return out
def state(m,q,v):
 sid=q['sid'];pl=q['place']
 out=stage(m,q,v)
 if (out/'receipt.json').exists():return 'printed'
 if v=='base':return 'base'
 data=V/'drawing'/pl/v
 if not(data/'optic'/(sid+'.json')).is_file():return 'optics'
 if m=='python':
  folder=data/'impressions'
  if not(folder/'batch.json').exists():return 'setup'
  if not(folder/'0001.jpg').exists():return 'empty'
  end=get(data/'optic'/(sid+'.json'))['end']
  if not(folder/(f'{end:04d}.jpg')).exists():return 'busy'
  return 'ready'
 if not(V/'portraiture'/pl/v/'takes'/sid/'reel.json').exists():return 'busy'
 return 'ready'
def shots(which):
 table={}
 for group in which:
  v,keys=group.split('@')
  for q in filterset(keys.split(',')):
   sid=q['sid']
   assert sid not in table
   table[sid]=q,v
 return table
def process(m,op,groups):
 table=shots(groups)
 path,pick=load_pick(m)
 todo=[];summa={}
 for sid,(q,v) in table.items():
  item=state(m,q,v)
  if sid in pick and v==pick[sid]['revision']and item=='printed':item='picked'
  stat=summa.setdefault(item,[0,0]);stat[0]+=1;stat[1]+=q['frames']
  if op=='print'and item=='ready':todo.append((q,v))
  if op=='choose'and item in ('printed','picked'):todo.append((q,v))
  if op=='proof':todo.append((q,v))
 print(m,op,summa,flush=True)
 assert op in ('list','print','choose','proof')
 for q,v in todo:
  sid=q['sid']
  if op=='print':
   using(q,m,v)[0](q)
   continue
  info=verify(m,q,v,True)
  assert info['binding']['performances']['version']==v
  if op=='choose':
   pick[sid]=dict(revision=v,grade=info['grade']['sha256'],stack=info['stack']['sha256'],model=info['binding']['model'])
  print(m,v,sid,info['unique'],info['grade']['sha256'][:10],flush=True)
 if op=='choose':
  record(m,pick)
  print('当前选用',m,len(pick),sum(q['frames']for q in tl if q['sid']in pick),flush=True)
if __name__=='__main__':process(sys.argv[1],sys.argv[2],sys.argv[3:])