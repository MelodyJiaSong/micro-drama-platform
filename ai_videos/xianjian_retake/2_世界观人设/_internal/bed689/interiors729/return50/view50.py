from pathlib import Path
import sys,json,hashlib,math,statistics
from PIL import Image, ImageDraw, ImageStat, ImageOps
R=Path(__file__).resolve().parent
B=R.parents[1];M=B/'m50';G=R/'game'
J=lambda p:json.loads(p.read_text('utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def grid(items,f,w=320,h=200,n=4):
 im=Image.new('RGB',(n*w,(h+18)*math.ceil(len(items)/n)),(27,26,25))
 d=ImageDraw.Draw(im)
 for i,(p,label) in enumerate(items):
  x=(i%n)*w;y=(i//n)*(h+18)
  with Image.open(p) as src:
   a=ImageOps.contain(src,(w,h),Image.Resampling.LANCZOS);im.paste(a,(x,y+18))
  d.text((x+2,y+1),label,fill='white')
 im.save(f,quality=96,subsampling=0)
def game():
 for f in list(G.glob('walkable_*.json')):
  k=f.stem[9:]
  files=sorted(G.glob(k+'_axis*/walk.json'))+sorted(G.glob(k+'_door*/walk.json'))
  items=[]
  for v in files:
   t=J(v)
   if 'axis' in v.parent.name:
    rows=[t[round(i*(len(t)-1)/min(len(t)-1,9))] for i in range(min(len(t),10))]
   else:rows=[q for i,q in enumerate(t) if i>0 and (q['map']!=t[i-1]['map'] or abs(q['u']-t[i-1]['u'])+abs(q['v']-t[i-1]['v'])>6)][:1]
   for q in rows:
    path=v.parent/q['frame'];assert sha(path)==q['sha256']
    items.append((path,f"{v.parent.name}:{path.stem} m{q['map']} ({q['u']:.0f},{q['v']:.0f})"))
  if items:grid(items,R/('pal_'+k+'.jpg'))
def measure(f):
 with Image.open(f) as im:
  rgb=im.convert('RGB');gray=rgb.convert('L');hist=gray.histogram();n=sum(hist);quant=[]
  for q in [.05,.5,.95]:
   total=0
   for i,v in enumerate(hist):
    total+=v
    if total>=n*q:quant.append(i);break
  return dict(path=f.relative_to(B).as_posix(),sha256=sha(f),size=im.size,mean=[round(v,1)for v in ImageStat.Stat(rgb).mean],p5_50_95=quant,lt10=round(sum(hist[:10])/n,4),gt245=round(sum(hist[246:])/n,4))
def look():
 sets={'yuhang':J(M/'selection.json'),**J(M/'variants.json')}
 ref={a['path']:a for a in J(M/'photo729.json')};records={}
 for state,group in sets.items():
  for room,paths in group.items():
   if room=='inn':continue
   key=state+'_'+room;records[key]={};gridpaths=[]
   for rel in paths:
    path=B/rel; a=path.stem;rec=measure(path);assert rec['sha256']==ref[rel]['sha256']
    rec['id']=ref[rel]['id'];records[key][a]=dict(photo=rec)
    if a=='plan':candidate=M/'inspection'/('plans_'+state)/(room+'_plan.jpg')
    elif room in ('store','bed'):candidate=M/'inspection'/('yuhang_store' if room=='store' else 'yuhang')/(a+'.jpg')
    else:candidate=M/'inspection'/('house_'+state)/(room+'_'+a+'.jpg')
    gridpaths.append((path,rel))
    if candidate.exists():
     try:source=measure(candidate)
     except Exception:continue
     records[key][a]['inspection']=source
     gridpaths.append((candidate,'m50 '+candidate.relative_to(M/'inspection').as_posix()))
   grid(gridpaths,R/(key+'.jpg'),696,404,2)
   print(key,[(k,x['photo']['p5_50_95'],x['inspection']['p5_50_95'])for k,x in records[key].items() if 'inspection' in x],flush=True)
 (R/'viewcheck.json').write_text(json.dumps(records,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
 if 'game' in sys.argv:game()
 if 'look' in sys.argv:look()
