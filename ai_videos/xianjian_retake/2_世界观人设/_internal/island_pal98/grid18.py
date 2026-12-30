"""98 版地图 6 / 25，浮叶接驳和平台。静态石台、渡叶落点和实际可走格不是同一个集合。"""
from pathlib import Path
import numpy as np, json,collections,hashlib,math
base18=Path(__file__).resolve().parent
def evidence(folder):return json.loads((base18/'traversal'/folder/'survey.json').read_bytes())
def pixels(game_map):
 values=np.load(base18/('map'+str(game_map)+'.npy'))
 return {(x+y+h,y-x):(int(t)&255,(int(t)>>16)&255,not bool(int(t)&8192))for(y,x,h),t in np.ndenumerate(values)}
pads=[(62.5,-29.5),(76.5,-29.5),(76.5,-15.5),(64.5,28.5),(64.5,42.5),(78.5,42.5),(106.5,-4.5),(106.5,7.5),(118.5,7.5),(125.5,33.5),(125.5,48.5),(110.5,48.5)]
large=[(30,-1),(44,17)]
trigger=(89.5,25.5)
guards=[(79,43),(107,-4),(126,34),(30,-1),(44,17),(63,-29)]
bridges=[(0,1),(1,2),(3,4),(4,5),(6,7),(7,8),(9,10),(10,11)]
def cover(pt,ctr,size):
 u,v=[abs(i-j)for i,j in zip(pt,ctr)]
 return max(u,v)<=size and u+v<=1.425*size
def fixed(q):
 u,v=q
 for idx,p in enumerate(pads):
  if cover(q,p,2.79):return 'islet'+str(idx)
 if cover(q,trigger,3):return 'switch'
 for n,p in enumerate(large):
  if cover(q,p,6.19):return 'garden'+str(n)
 for i,j in bridges:
  x,y=pads[i];z,w=pads[j]
  if min(x,z)-.55<=u<=max(x,z)+.55 and min(w,y)-.55<=v<=max(w,y)+.55:return 'walk'+str(i)
 if 89<=u<=91 and v>=46:return 'south'
 if 87<=u<=91 and v<=-23:return 'north'
 return ''
def atlas(opened=False,six=False):
 grid=pixels(25 if opened else 6)
 inputs=['moat']+sorted(p.name for p in (base18/'traversal').glob('lotus*')if(p/'survey.json').is_file()and evidence(p.name)['map']==18)
 graph={};jumps=[];seen=set();edges=set()
 for key in inputs:
  a=evidence(key)
  points={tuple(map(int,p))for p in a['seen']}
  seen.update(points)
  for p,k,q,target in a.get('excluded',{}).get('automaticTransitions',[]):
   src=tuple(map(int,p));dst=tuple(map(int,target))
   if q==18 and (src,dst)not in jumps:jumps.append((src,dst))
  for p in points:
   for d in ((0,1),(1,0)):
    q=(p[0]+d[0],p[1]+d[1])
    if q in points:edges.add((p,q))
  graph[key]=sorted(points)
 arrivals={p for a in jumps for p in a}
 when_open={tuple(map(int,v)) for v in evidence('canal')['seen']}
 if opened:
  graph['canal']=sorted(when_open);seen.update(when_open)
  for x,y in when_open:
   for q in ((x+1,y),(x,y+1)):
    if q in when_open:edges.add(((x,y),q))
 cls={};foot={tuple(v['cell']):v['estimate']for v in json.loads((base18/'traversal/steps18/surveyed.json').read_bytes())}
 for q,(bot,f,ok)in sorted(grid.items()):
  u,v=q
  if not(22<=u<=135 and -39<=v<=57):continue
  k=fixed(q)
  if k:cls[q]=k;continue
  if f in (6,23,27) or (opened and u==89 and -22<=v<=22):k='pillar'
  elif q in arrivals or f==98 or foot.get(q)=='copper':k='ferry'
  elif q in seen or bot in (92,96,99,100)or f in (94,99,102,152):k='green'
  elif bot in (84,85,86,87,88,89,90,91)or f in (103,104,105,106,107,108,109,110,111,112,113,114,142,143,145,146):k='flora'
  elif bot in (6,7)and not f:k='low'
  if k:cls[q]=k
 return dict({k:v for k,v in locals().items()if k in ('opened','six','graph','jumps','seen','edges','arrivals','when_open','cls','foot','grid')})
def export(net):
 return dict(state='19'if net['opened']else '18/6'if net['six']else '18',routes=net['graph'],jumps=net['jumps'],locations=[list(a)+[b]for a,b in sorted(net['cls'].items())],edges=sorted(net['edges']))
if __name__=='__main__':
 a=atlas();print(len(a['seen']),len(a['foot']),len(a['edges']),len(a['jumps']),len(a['arrivals']));print('少',a['seen']-set(a['cls']),'实走少',a['seen']-a['foot'].keys())
 for k in ('moat','lotus200','lotus215','lotus219','lotus226','lotus231','lotus238','lotus247'):
  if not k in a['graph']:continue
  p=a['graph'][k];print(k,len(p),collections.Counter(a['cls'][q]for q in p))
 for name,c in [('pre',a),('post',atlas(True))]:
  print(name,collections.Counter(c['cls'].values()))
  (base18/('grid18_'+name+'.json')).write_text(json.dumps(export(c),ensure_ascii=False),'utf8')
 print('可达残项',[(q,a['cls'][q])for q in a['arrivals']if q not in a['seen']])
