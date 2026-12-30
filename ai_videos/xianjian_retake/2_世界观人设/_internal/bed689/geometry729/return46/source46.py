"""复核 PAL98 实走与定装/同版勘景的指纹。仅派生核对索引。"""
from pathlib import Path
import sys,json,hashlib,math,collections,functools
W=Path(__file__).resolve().parent;G=W.parent;B=G.parent;D=B.parents[2];repo=D.parents[1];M=B/'m43';T=B/'m46';A=repo/'.audit/adhoc_agents/2026-12-29/room729/spawns/geometry/return46'
def J(p):return json.loads(p.read_bytes())
@functools.cache
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ref(p):return p.relative_to(repo).as_posix()
def doc(p):return {'path':ref(p),'sha256':sha(p)}
def save(n,d): (W/n).write_text(json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
def game():
 g=W/'game';mapfile=g/'walkable_exits.json';grid=J(mapfile);seed=D/grid['checkpoint']
 assert grid['sha']==sha(seed)
 start=(95,17);dirs=[(0,1),(-1,0),(0,-1),(1,0)]
 results={}
 for f in sorted(g.glob('*/walk.json')):
  seq=J(f);v=start;trace=[];errors=[]
  for i,point in enumerate(seq):
   shot=f.parent/point['frame'];assert point['sha256']==sha(shot)
   if i:
    for key in point['seq'].strip('G.'):
     dx,dy=dirs[int(key)];v=v[0]+dx,v[1]+dy
   if v!=(point['u'],point['v'])or point['map']!=5:errors.append(i)
   trace.append(dict(expect=v,actual=[point['u'],point['v']],image=doc(shot)))
  results[f.parent.name]={'walk':doc(f),'trace':trace,'errors':errors,'closed':trace[-1]['actual']==list(start)and not errors}
 print('game',len(grid['seen']),len(grid['blocked']),len(grid['exits']),[(n,len(r['trace']),r['closed'],r['errors'][:1])for n,r in results.items()],flush=True)
 save('source_game.json',dict(seed=doc(seed),engine=doc(repo/'Pal98/_capture/pal_rec.exe'),grid=doc(mapfile),seen=len(grid['seen']),blocked=len(grid['blocked']),gates=grid['exits'],runs=results))
def visual():
 from PIL import Image,ImageDraw
 picked=J(T/'selection.json');picked.update({'after_'+k:v for k,v in J(T/'variants.json')['yuhang_after'].items()})
 prev=J(G/'views.json')['reviewSet']
 formal={r['path']:r for r in J(T/'photo729.json')}
 changed={};out={};pictures=[];same=[]
 for r,imgs in picked.items():
  for i,path in enumerate(imgs):
   p=B/path;meta=formal[path];assert meta['sha256']==sha(p)
   key=r+'/'+p.stem
   follow=next((e for e in prev[r] if Path(e['path']).stem==p.stem),None);assert follow
   out[key]=doc(p)
   if follow['sha']==sha(p):same.append(key)
   else:changed[key]=[follow['path'],ref(p)];pictures.append((key,p))
 render={}
 for p in sorted(T.rglob('*.jpg')):
  detail=p.with_suffix('.json')
  if not detail.is_file():detail=p.with_suffix('.receipt.json')
  if not detail.is_file():continue
  meta=J(detail)
  if meta.get('image')!=sha(p):continue
  label=next((k for k in ('yuhang','yuhang_after')if meta.get('project')==sha(T/(k+'_689.blend'))),None)
  if not label:continue
  title=label+'>'+p.stem
  render[ref(p)]=dict(label=title,file=doc(p),record=doc(detail))
  pictures.append((title,p))
 save('source_photos.json',dict(photos=out,same=same,changed=changed,renders=render))
 print('views',len(out),len(same),changed,[(p[0],p[1].name)for p in pictures if '>'in p[0]],flush=True)
 def make(name,items,cols,rows,width,height):
  batch=cols*rows
  for i in range(0,len(items),batch):
   pack=items[i:i+batch];out=Image.new('RGB',(width*cols,(height+20)*math.ceil(len(pack)/cols)),(16,16,16));draw=ImageDraw.Draw(out)
   for index,(caption,p)in enumerate(pack):
    with Image.open(p)as im:
     im=im.convert('RGB');im.thumbnail((width,height));x=(index%cols)*width;y=(index//cols)*(height+20)
     out.paste(im,(x,y));draw.text((x+8,y+height),caption,fill='white')
   out.save(W/(name+'_'+str(i//batch)+'.jpg'),quality=94)
 make('contact',pictures,2,3,640,360)
 game=J(W/'source_game.json')['runs']
 for label,seq in game.items():
  if label=='south':continue
  paths=[(label+'  '+str(idx)+' '+str(v['actual']),repo/v['image']['path'])for idx,v in enumerate(seq['trace']) if idx<=len(seq['trace'])//2 or idx==len(seq['trace'])-1]
  make(label,paths,4,4,320,200)
if __name__=='__main__':game();visual()

