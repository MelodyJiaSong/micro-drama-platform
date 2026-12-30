from base import *
import numpy as np,cv2
s=art/'_internal/stages'
def feat(f):
 a=cv2.imdecode(np.fromfile(f,dtype=np.uint8),1)
 return cv2.resize(a,(24,15),interpolation=cv2.INTER_AREA).astype('f')
result={}
for k,refs in read(s/'survey_raw.json').items():
 for ref in refs:
  old=Path(ref['path']);new=Path(str(old).replace('field685','field688'))
  if old!=new and new.is_file() and sha(new)==ref['sha256']:
   result[k]=dict(path=new.as_posix(),sha256=sha(new));break
print(len(result),[k for k in read(s/'survey_raw.json') if k not in result][:20])
save(w/'match688.json',result)

