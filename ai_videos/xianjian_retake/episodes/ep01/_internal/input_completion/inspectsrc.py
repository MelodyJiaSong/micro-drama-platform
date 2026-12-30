from inventory import *
from PIL import Image,ImageDraw,ImageOps
def contact(pairs,dest,n=6,wid=192,h=112):
 im=Image.new('RGB',(wid*n,((len(pairs)+n-1)//n)*(h+18)),'white');draw=ImageDraw.Draw(im)
 for i,(label,p) in enumerate(pairs):
  xy=(i%n*wid,i//n*(h+18));draw.text(xy,label,fill='black')
  pic=Image.open(p).convert('RGB');pic.thumbnail((wid,h));im.paste(pic,(xy[0],xy[1]+16))
 im.save(w/dest,quality=85)
if __name__=='__main__':
 pairs=[(str(i),a['path']) for i,a in enumerate(assets.values()) if a['category']=='背景' and a['kind']=='image' and (Path(a['path']).name.startswith('bg') or a['id'].startswith('ref_'))]
 print(len(pairs));contact(pairs,'world.jpg',8,150,82)
 save(w/'world.json',{k:v for k,v in pairs})
 print('ep1',read(sh/'index.json')['fps'],[p.name for p in (ep/'previews/ep01_hall098_cut').iterdir()][:6])
 for key,sc,sid,n,a,b,f,v in iterate():
  if 'board' not in b and sc['part']!='ep01':print(key,a['id'],str(b.get('clips'))[:160])
 print('cast',str(read(ep/'_internal/arc10_v4/cast.json'))[:290])
 print('bg',[(a['title'],Path(a['path']).name) for a in assets.values() if a['category']=='背景' and a['kind']=='image'][-15:])
