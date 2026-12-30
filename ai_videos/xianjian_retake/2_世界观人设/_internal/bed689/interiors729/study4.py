from pathlib import Path
import json,re,collections,hashlib,math
o=Path(__file__).resolve().parent;b=o.parent;m=b/'m42'
def read(path):return json.loads(path.read_bytes())
def obj(v):return read(o/(v+'_observed.json'))
p=obj('m38_yuhang'); d=obj('m42_yuhang'); z=obj('m42_yuhang_after')
def center(r):return tuple(round((a+b)/2,3) for a,b in zip(*r[:2]))
def nm(k):return re.sub(r'\.\d+$','',k)
def size(r):return tuple(round(b-a,3)for a,b in zip(*r[:2]))
def group(obs=d,match='.',box=(-15,15,-14,7,-.3,7.5)):
 for n,r in obs.items():
  x,y,h=center(r);lo,hi,bot,top,fl,roof=box
  if lo<=x<=hi and bot<=y<=top and fl<=h<=roof and re.search(match,n):yield n,r
for f in ('yuhang_actor_bed','yuhang_actor_annex','yuhang_after_actor_hall','yuhang_after_actor_branch','yuhang_actor_kitchen'):
 t=read(m/(f+'.json'));print(f, list(t),str(t)[450:850],('distances',str(t['distances'])[:260]),str(t['intersections'])[:80],str(t['ground'])[:80])
for key in ['yuhang','yuhang_after']:
 t=read(m/(key+'_through.json'))
 print(key,t['incomplete'],str(t['contacts'])[:60],[(v['start'],v['end'],v['origin'],v['width'],v['height'])for v in t['portals'] if not 'inn' in str(v)][:12])
 t=read(m/(key+'_sweep729.json'))
 print(key,[(n,round(r['end']-r['start'],3),r['samples'],len(r['hits']))for n,r in t['components'].items() if not '西舍' in n][:19])
for n,r in group(d,'卧 · 抽屉$|卧 · 格门边|卧 · 书架顶|卧 · 门内小柜$|柜底屉$|柜底屉\\.0|厨房柜|瓷碗|叠碗|炉灶|案面|拼板|碗架陶罐|角柜门|小柜门|柜门轴|格门框|碗叠|提环|^屉面|篾编圈.025|^篾片.025',(-15,13,-8,6,-.1,6.0)):
 if '提环' in n or '拼板' in n:continue
 print(n,center(r),size(r))
print((b/'entryTurn701.py').read_text('utf8')[900:2600])
print([f.name for f in (m/'checks729').glob('*.json')])

