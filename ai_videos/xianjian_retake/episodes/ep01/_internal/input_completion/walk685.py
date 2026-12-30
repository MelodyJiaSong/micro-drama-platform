from code import *
p=Path(__file__).with_name('field.py')
edit(p,("with tempfile.TemporaryDirectory() as tmp:",'''with tempfile.TemporaryDirectory(dir=out) as tmp:'''),("shutil.copyfile(a,tmp/a.name)","(tmp/a.name).hardlink_to(a)"))
from field import *
jobs=[]
for s in sorted(db):
 pts=list(db[s])
 a=pts[0];b=max(pts,key=lambda r:abs(r[0]-a[0])+2*abs(r[1]-a[1]))
 c=max(pts,key=lambda r:min(abs(r[0]-q[0])+2*abs(r[1]-q[1]) for q in [a,b]))
 for k,(xy,move) in enumerate(zip([a,b,c],['222222','00000333','111113333'])):
  jobs.append((db[s][xy],f'{s:03}_{k}',move))
def run(job):
 f,i,move=job
 try:
  data=play(*job)
  save(out/(i+'.json'),data)
 except Exception as e:print(i,e,flush=True)
with concurrent.futures.ThreadPoolExecutor(5) as ex:list(ex.map(run,jobs))
print(len(list(out.glob('*.json'))))
