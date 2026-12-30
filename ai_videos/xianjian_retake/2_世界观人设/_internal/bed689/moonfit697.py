"""保留原算法的覆盖密度及局部防翻转，使用本实例的范围和点位。每条相邻边重新回到重开后的工程检查。"""
import sys,os,json,hashlib
from pathlib import Path
p=Path(__file__).parent
def projected(k,u,v):
 if k=='stonegate':
  return ((u-71.5)*.61,(5.5-v)*.65,0)
 return ((u-111)*.56,(79.5-v)*.56,0)
# Reuse the reviewed floor-slice and trajectory algorithms with this building's bounding box and nominal pitch.
def codes(fn):return (p/fn).read_text('utf-8-sig')
occ=codes('occupancy691.py').split('def load(')[0].replace('l,b=-18,-34','l,b=-16,-18').replace('4050,3600','5300,3200').replace('enumerate([0,3.6],1)','enumerate([0],1)').replace('1.82','1.862').replace('.083','.023')
pathcode=codes('fit692.py')
fit=pathcode[:pathcode.index("from occupancy691")]+pathcode[pathcode.index('def indices('):pathcode.index("if __name__")]
fit=fit.replace('projection(card,u,v)','projected(card,u,v)').replace("want=.476 if card not in ('hall','loft') else .61","want=.61 if card=='stonegate' else .56").replace('sd-.24','sd-.278').replace('sd-.218','sd-.247').replace('<20.5','<23.5')
fit=fit.replace("[(a-1.45,a+1.45) for a in start.ravel()] if card=='inn' else None","[(a-.895,a+.895) for a in start.ravel()]")
exec(compile(occ+'\n'+fit,'walkfit','exec'))
def process(v,k):
 path=p/v/'study'
 if not (path/(k+'_level1.npz')).is_file():make(v,k)
 occ=np.load(path/(k+'_level1.npz'))
 d=occ['distance'];h=occ['hit'];keys=['',*occ['items']]
 charts={}
 for card in ['shuiyue','stonegate']:
  q=p/'game'/('walkable_'+card+('_single'if card=='shuiyue'else'')+'.json');g=json.loads(q.read_bytes())
  if card=='stonegate':
   # Exclude the public shore beyond the bridge and the rear of the building, which do not belong to this location.
   g['seen']=[a for a in g['seen'] if 6<=a[1]<=25 and 63<=a[0]<=83]
  orig=np.asarray([projected(card,*a)for a in g['seen']]);X=np.rint((orig[:,0]-l)*scale).astype(int);Y=np.rint((orig[:,1]-b)*scale).astype(int)
  problems=[(a,keys[q])for a,q in zip(g['seen'],h[Y,X])if q]
  print(k,card,'centres on objects',len(problems),problems[:14],flush=True)
  r=solve(g,card,d);r.update(source=hashlib.sha256(q.read_bytes()).hexdigest(),project=str(occ["project"]))
  charts[card]=r
  failures=[]
  for pos,pt in r['positions']:
   x,y,z=pt
   if (dd:=d[round((y-b)*scale),round((x-l)*scale)])<22.9:failures.append([pos,float(dd)])
  print('final',len(failures),failures[:22],flush=True)
 (path/(k+'_chart.json')).write_text(json.dumps(charts,ensure_ascii=False),'utf8')
if __name__=='__main__':
 for k in sys.argv[2:]:process(sys.argv[1],k)

