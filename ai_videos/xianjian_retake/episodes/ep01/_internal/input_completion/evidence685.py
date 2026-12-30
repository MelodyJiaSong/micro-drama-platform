from base import *
from PIL import Image,ImageStat
S=art/'_internal/stages';P=S/'edition04';F=S/'field685/routes'
g=d/'0_research/game_capture/_internal'
idx="""bed:1 hall:2 loft:4 inn:26 west:4 kitchen:25 lower:4 annex:5 middle:4 sickbed:23 lane:9 town:7 well:8 fruit:7 dry:9 farm:10 rice:11 medicine:12 pier:30 fish:14 meat:15 veg:16 sauce:17 bun:18 shore:19 shrine:20 wharf:20 smith:21 crossing:22 salt:11 east:22 bay:31 landing:31 path:32 forest:33 lotusmaze:35 mazeleaf:34 mercy:36 willow:39 stonepair:41 clearwell:43 pill:42 palace:44 hallway:41 hill:53 temple:58 tomb:70 suzhou:89 su:100 stay:110 ring:115 map120:120 guest:118 env-7f754d4f113e:119 map129:129 map150:150 map160:160 map184:184 map194:194 map214:214 env-8eb54fd89a95:242 env-1443e4bd4f62:281 env-af97776f0bb6:308 env-27d8a0c029de:390 env-6ab52a34eaca:403 env-14d6faa40c41:417 env-1e3909fc8313:491 env-505f776ee6df:535 env-b3c7b81189c9:554 jar:17 shelf:14 spark:40 mazestart:34 leafboard:34 leafride:35 leafturn:35 mazepost:35 guardianward:37 lotuslake:41 courtyard:41 bridgeback:41 lotusclose:41 stonegate:41 morning:47 palacereverse:43 palaceincense:44 vow:46 pillclose:42 poolside:43 map125:125 map142:142 map156:156 map165:165 map173:173 map176:176 map200:200 map208:208"""
ids={a.split(':')[0]:int(a.split(':')[1]) for a in idx.split()}
assert set(reg['environments'])-set(ids)=={'drealm'}
from functools import lru_cache
@lru_cache(None)
def trace(tag,i):
 f=F/tag/str(i)/'trace.json'
 return read(f)['states'] if f.exists() else []
def take(f):
 return dict(path=f.as_posix(),sha256=sha(f))
import cv2,numpy as np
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
def evidence(name,tag):
 n=ids.get(name)
 if tag=='shuiyue_after':n=71
 if tag=='yuhang_after':n=78
 if not n:return []
 if n<3:
  return [dict(**take(S/f'field685/main/002_{i:04}.png'),label=f'开局路线 · 第 {i+1} 段') for i in ([0,1] if n==1 else [11,12])]
 return picks(n)
data={}
for k,b in reg['buildings'].items():
 for name in b['cameras']:
  data[k+'/'+name]=evidence(name,k)
save(S/'survey_raw.json',data)
print(collections.Counter(map(len,data.values())),[k for k,v in data.items() if len(v)<2])
