from base import *
from PIL import Image,ImageDraw
R=art/'_internal/stages';R.mkdir(exist_ok=True)
info={}
canvas=Image.new('RGB',(1200,16*105))
for i,(k,en) in enumerate((kv for kv in reg['environments'].items() if not kv[1]['blender'])):
 f=Path(assets[en['master']['id']]['path'])
 im=Image.open(f)
 info[k]=[str(f),en['title'],en['master']['sha256']]
 x=i%5*240;y=i//5*105
 im.thumbnail((238,90));canvas.paste(im,(x,y))
 ImageDraw.Draw(canvas).text((x,y+89),str(i)+' '+k,fill='white')
canvas.save(w/'inventory2.jpg',quality=92)
save(R/'sources.json',info)
print(len(info))

