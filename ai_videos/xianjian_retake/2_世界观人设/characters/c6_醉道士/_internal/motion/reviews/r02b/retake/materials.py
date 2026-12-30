import sys,json,hashlib,difflib,re,cv2,numpy as np
from pathlib import Path
rt=Path(__file__).resolve().parent;r=rt.parent;m=rt.parents[2];c=m.parents[1]
cv2.setNumThreads(1)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def read(p):return cv2.imdecode(np.frombuffer(p.read_bytes(),dtype='uint8'),1)
def scale(x,w):return cv2.resize(x,(w,round(w*x.shape[0]/x.shape[1])),interpolation=cv2.INTER_AREA)
def save(n,x):(rt/(n+'.jpg')).write_bytes(cv2.imencode('.jpg',x,[1,96])[1])
if __name__=='__main__':
 h={};oldreport=(r/'report.md').read_text(encoding='utf-8-sig')
 for k in ['a611','a615','a616','a619','a621','a622','a624']:
  v='v007' if k in ['a622','a624'] else 'v006';prefix='actions/'+k+'/';doc=c/prefix/(k+'.md');d=doc.parent/'ref';u=d/'unity'/v;t=m/'takes'/v/k
  bef=m/'history'/'v006'/k/(k+'.md')
  prior=load(r/(k+'.json'))['hashes']; assert sha(r/(k+'.json')) in oldreport
  source_match=sha(bef)==prior[prefix+k+'.md']
  changes=[(name if name.startswith(prefix) else name.split('/')[-1]) for name,h0 in prior.items() if not (c/name).exists() or sha(c/name)!=h0]
  now={p.relative_to(c).as_posix():sha(p) for p in [doc,*sorted(d.glob('*.png')),*sorted(u.glob('*.*')),*[t/(x+'.csv') for x in ['pose','color','white','screen','contact','swords']]]}
  h[k]=dict(old=sha(bef),matches=source_match,altered=changes,version=v,now=now)
  old=bef.read_text(encoding='utf-8-sig').splitlines();new=doc.read_text(encoding='utf-8-sig').splitlines()
  print(k,v,'previous matches',source_match,'changed',changes,flush=True)
  for line in difflib.unified_diff(old,new,n=0):
   if line.startswith('+') and 'http://' not in line and not re.match(r'^\+\| a[0-9]',line) and not re.search('[a-f0-9]{64}',line):print(line)
  save(k+'src',np.vstack([scale(read(p),1184) for p in sorted(d.glob('*.png'))]))
 for rev in ['v006','v007']:
  z=c/'motion'/rev/('C6Motion_J43_'+rev+'.zip'); h[rev]=sha(z)
  assert sha(z)==load(m/'takes'/rev/'source.json')['archiveSha']
 (rt/'materials.json').write_text(json.dumps(h,ensure_ascii=False,indent=2),encoding='utf-8')
