from recut import *
from updatecard import cut
def frame(k):return v8/'new'/('LY45b_%d.png'%k)
def split8():
 for j,(ids,_,__) in enumerate(sets8):
  f=v8/f'face{j}.png';check=f.with_suffix('.jpg')
  if not f.exists()or check.exists():continue
  xs,ys=cut(f)
  print(j,xs,ys)
  for i,k in enumerate(ids):
   x=i%2;y=i//2
   u=min((xs[x+1]-xs[x]-12)//16,(ys[y+1]-ys[y]-12)//9)
   assert u>=40
   crop(f,[16*u,9*u,(xs[x]+xs[x+1]-16*u)//2,(ys[y]+ys[y+1]-9*u)//2],frame(k))
  ff('-i',f,'-vf','scale=856:-2','-q:v',1,check)
def other():
 for n in (3,4):
  dst=v8/f'sheet{n}';dst.mkdir(exist_ok=True)
  fs=list(dict.fromkeys(q['image']for i in read(new(n)/'audio_preview.json')['items']if int(i['chapter'][1:])>=38 for q in i['frames']if 'lockLY45/'not in q['image']))
  save(v8/f'others{n}.json',fs)
  def render1(ix):
   j,f=ix
   ff('-i',f,'-vf','scale=188:106','-frames:v',1,dst/f'pic{j:03}.png')
  with cf.ThreadPoolExecutor(4)as pool:list(pool.map(render1,enumerate(fs)))
  ff('-i',dst/'pic%03d.png','-vf',f'tile=5x{(len(fs)+4)//5}','-frames:v',1,v8/f'other{n}.jpg')
if __name__=='__main__':
 split8()
 if 'other'in sys.argv:other()
