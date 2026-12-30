from code import *
p=Path(__file__).with_name('evidence685.py')
s=p.read_text('utf-8-sig');s=s[:s.index('def picks')]+'''import cv2,numpy as np
def feat(path):
 a=cv2.imdecode(np.fromfile(path,dtype=np.uint8),1)
 return cv2.resize(a,(32,20),interpolation=cv2.INTER_AREA).astype('f')
@lru_cache(None)
def pool(tag,i):
 return [(r,feat(F/tag/str(i)/(str(r[0])+'.png'))) for r in trace(tag,i)]
@lru_cache(None)
def picks(n):
 e=read(g/f'G{n:03}/r01/evidence.json')
 t=e.get('take',{});tag=Path(e.get('source','')).name
 refs=sorted((g/f'G{n:03}/r01').glob('take*.png')) or sorted((g/f'G{n:03}/r01').glob('pos*.png'))
 if not refs:return []
 feats=[feat(f) for f in refs]
 result=[]
 for i in (0,1):
  scores=[]
  for r,img in pool(tag,i):
   if t.get('maps') and r[2] not in t['maps'] or img.std()<14:continue
   err=min(np.abs(img-x).mean() for x in feats)
   scores.append((err,r))
  for err,r in sorted(scores):
   file=F/tag/str(i)/(str(r[0])+'.png')
   if err>29:break
   if result and sha(file)==result[0]['sha256']:continue
   result.append(dict(**take(file),label=f'复走 {i+1} · S{r[2]} · {r[7]/1000:.1f}s',distance=round(float(err),2)))
   break
 for file in refs:
  if len(result)>=2:break
  if not result or sha(file)!=result[0]['sha256']:result.append(dict(**take(file),label=f'原采集 G{n:03} · {file.stem}'))
 return result
''' +s[s.index('def evidence'):]
s=s.replace('return picks(n)','return picks(n)').replace("if n<3:","if n<3:")
p.write_text(s,'utf8')

