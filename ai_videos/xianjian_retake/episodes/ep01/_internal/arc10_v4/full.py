from gallery import *
from concurrent.futures import ThreadPoolExecutor
import numpy as np
def stats(path):
 with Image.open(path)as im:
  x=np.asarray(im.convert('RGB'),dtype=np.float32)
  h,v=x.shape[:2];h0=h//24;v0=v//42
  z=x[:h0*24,:v0*42].reshape(24,h0,42,v0,3).mean(axis=(1,3)).reshape(-1)
  return z,h,v
def process(pair):
 original,preview=pair
 a,h,v=stats(original);b,h1,v1=stats(preview)
 c=np.corrcoef(a,b)[0,1]
 result=dict(sim=round(c,4),size=[v,h],before=[v1,h1],original=original)
 if c>=.94 and abs(v/h-16/9)<.05 and v>v1:
  path=w/'full'/(sha(Path(original))[:24]+'.webp')
  if not path.exists():ff('-i',original,'-threads',1,'-quality',94,'-compression_level',3,'-pix_fmt','yuv420p','-frames:v',1,path)
  result['image']=rel(path)
 return preview,result
if __name__=='__main__':
 (w/'full').mkdir(exist_ok=True)
 pairs=set()
 for n in range(1,5):
  for t in read(w/f'layout{n}.json')['items']:
   for f in t['frames']:
    if f.get('original') and f['original']!=f['image'] and Path(f['original']).is_file()and f['image'].endswith('.webp'):pairs.add((f['original'],f['image']))
 with ThreadPoolExecutor(4)as pool:r=dict(pool.map(process,sorted(pairs)))
 save(w/'larger.json',r)
 print(len(pairs),len(r),len([x for x in r.values()if x.get('image')]),[(Path(k).name,v['sim'])for k,v in r.items()if 'image'not in v][:15])
