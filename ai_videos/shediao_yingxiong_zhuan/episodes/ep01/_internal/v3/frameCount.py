"""预览重排的进度以逐镜源帧、光学层、成片记录区分。不代替质检。"""
import sys,time
from pathlib import Path
import json
v=Path(__file__).resolve().parent
def get(p):return json.loads(p.read_text('utf8'))
tl=get(v/'timelineJ.json')
items={pl:rev for arg in sys.argv[1:]for rev,places in [arg.split('@')]for pl in places.split(',')}
now=time.time()
for mode in ['film','python']:
 print(mode)
 rtot=ctot=gtot=xtot=0
 for pl in get(v/'places.json'):
  n=sum(q['frames']for q in tl if q['place']==pl)
  rev=items.get(pl,'?')
  root=v/'drawing'/pl/rev
  optics=root/'optic'
  pp=v/'portraiture'/pl/rev/'takes'
  p=root/'impressions'
  files=sorted(pp.glob('*/*.jpg'),key=lambda q:q.name) if mode=='film'else sorted(p.glob('????.jpg'))
  captured=len(files)
  if not captured and not root.exists():continue
  grade=sum(get(f)['grade']['frames']for f in (v/'photography'/'releaseJ'/('prints'if mode=='python'else'negatives')/'final'/rev).glob('*/receipt.json') if any(f.parent.name[4:]==q['sid']and q['place']==pl for q in tl))
  xtot+=n;ctot+=captured;gtot+=grade
  if n==grade:continue
  r=''
  if 1<captured<n:
   last=files[-1].stat().st_mtime;j=min(48,captured-1)
   rate=(last-files[-j-1].stat().st_mtime)/j
   r='Δ %.2fs，余约 %.1fm，%ds前'%(rate,rate*(n-captured)/60.,now-last)
  print(pl,rev,captured,n,'调光',grade,r)
 print('备选真帧',ctot,'待渲',18025-ctot,'调光',gtot,'待处理',18025-gtot)
