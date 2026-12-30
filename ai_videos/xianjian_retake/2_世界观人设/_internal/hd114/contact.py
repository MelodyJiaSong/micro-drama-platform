from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,json
w=Path(__file__).resolve().parent
reg=json.loads((w.parents[2]/'_internal/asset_registry.json').read_bytes())
db={x['id']:x for x in reg['assets']}
seen=set((w/'viewed.txt').read_text().splitlines()) if (w/'viewed.txt').exists() else {'yuhang/hall','yuhang/loft','yuhang_after/loft','yuhang_after/hall','yuhang/inn','island/willow'}
items=[e for home in reg['environments'].values() for e in [home,*home.get('variants',{}).values()] if all(e['views'].values()) and e['instance']+'/'+e['card'] not in seen]
items=items[:int(sys.argv[1])]
print(len(items))
if not items:sys.exit()
canvas=Image.new('RGB',(1000,len(items)*135),'#18181a');d=ImageDraw.Draw(canvas)
for idx,e in enumerate(items):
 k=e['instance']+'/'+e['card'];seen.add(k)
 d.text((4,idx*135),k,fill='white',font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',16))
 for j,link in enumerate(e['views'].values()):
  f=db[link['id']]['path'];im=Image.open(f);im.thumbnail((198,112));canvas.paste(im,(200*j,idx*135+21))
canvas.save(w/'sheet.jpg',quality=90)
(w/'viewed.txt').write_text('\n'.join(sorted(seen)))
