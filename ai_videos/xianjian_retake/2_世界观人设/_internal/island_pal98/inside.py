from survey import *
def explore(name,idx,stops):
 info=json.loads((root.parent/'bed689/game'/f'walkable_{name}.json').read_bytes())
 adj={}
 for a,k,c in info['trace']:
  if a==c:continue
  a,c=tuple(a),tuple(c)
  adj.setdefault(a,{})[c]=k
  adj.setdefault(c,{})[a]=(k+2)%4
 def route(a,b):
  q=deque([(a,[])]);seen={a}
  while q:
   at,path=q.popleft()
   if at==b:return path
   for target,k in adj[at].items():
    if target not in seen:q.append((target,path+[(target,k)]));seen.add(target)
  raise RuntimeError(b)
 p=Play(drama/info['checkpoint'],root/'game'/name/idx)
 try:
  m,at=p.act('R\nG....',True)
  for stop in stops:
   for target,k in route(at,stop):
    mm,at=p.act('G'+str(k)+'....',target==stop or len(p.log)%6==0)
    assert at==target,(at,target)
   print(idx,at,flush=True)
 finally:p.close()
if __name__=='__main__':
 hall=[(100,52),(96,56),(96,47),(96,43),(103,51)]
 pill=[(103,40),(103,31),(96,23),(110,26),(108,30)]
 pool=[(122,43),(122,31),(125,22),(115,22),(115,30)]
 room=[(114,34),(111,37),(108,38),(112,39),(116,36)]
 for i,stops in enumerate([hall+pill+pool+room,room[::-1]+pool[::-1]+pill[::-1]+hall[::-1]]):
  explore('shuiyue','room'+str(i),stops+[(111,78)])