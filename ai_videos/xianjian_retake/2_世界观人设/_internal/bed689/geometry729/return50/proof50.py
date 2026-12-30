from trace50 import *
import itertools
def sheets(rows,prefix,nx,ny,sx,sy):
 size=nx*ny
 for start in range(0,len(rows),size):
  a=rows[start:start+size]
  img=Image.new('RGB',(nx*sx,((len(a)+nx-1)//nx)*(sy+20)),(22,22,22))
  txt=ImageDraw.Draw(img)
  for i,(f,label)in enumerate(a):
   with Image.open(f)as im:
    im.thumbnail((sx,sy),Image.Resampling.LANCZOS)
    x,y=i%nx*sx,i//nx*(sy+20)
    img.paste(im,(x,y));txt.text((x+3,y+sy),label,'white')
  img.save(O/(prefix+str(start//size)+'.jpg'),quality=93)
def game():
 names=['inn','kitchen','hall','loft','bed','store','west','middle','sickbed']
 frames=[];count=0;report={}
 for name in names:
  entry=load(R/(name+'.json'))
  assert entry['sha']==sha(D/entry['checkpoint'])
  tab=load(R/f'walkable_{name}.json')
  assert entry['sha']==tab['sha']
  assert len(tab['seen'])==entry['seen']
  previous=set()
  ft=0
  for route in entry['routes']:
   h=route['route'];f=R/h/'walk.json';data=load(f);count+=len(data);ft+=len(data)
   assert all(sha(f.parent/s['frame'])==s['sha256'] for s in data)
   idx={0,len(data)//2,len(data)-2,len(data)-1}
   if h in ['inn_east','inn_south2','kitchen_1','store_1','bed_1']:idx.update(range(0,len(data),3))
   for i in sorted(idx):
    a=data[i];pt=(a['map'],a['u'],a['v'])
    if pt in previous and i!=len(data)-1:continue
    previous.add(pt)
    frames.append((f.parent/a['frame'],f"{h}/{a['frame']} {a['seq'].splitlines()[-1].strip('.')} m{pt[0]} {int(pt[1])},{int(pt[2])}"))
  report[name]=dict(cells=entry['seen'],routes=len(entry['routes']),frames=ft,transition=[v['last']for v in entry['routes']])
 print(report,count,'sample',len(frames))
 sheets(frames,'pal',4,5,320,200);dump(O/'gamesummary.json',report)
def photos():
 q=B/'m50'
 ac=load(q/'v2'/'acceptance.json')
 signed=load(q/'selection.json')
 variants=load(q/'variants.json')['yuhang_after']
 rows=[];refs={}
 for key,item in ac['tables'].items():
  names=(signed if key.startswith('yuhang/')else variants)[item['card']]
  assert len(names)==5
  for k,s in zip(names,item['photos']):
   p=B/k
   assert Path(s['path']).resolve()==p and sha(p)==s['sha256']
   with Image.open(p) as im:assert list(im.size)==s['size']
   rows.append((p,key+' / '+s['angle']))
   refs[k]=s['sha256']
 print(len(rows),list(ac['tables']))
 sheets(rows,'panel',5,3,410,231);dump(O/'photosrefs.json',refs)
if 'game' in sys.argv:game()
if 'photos'in sys.argv:photos()

