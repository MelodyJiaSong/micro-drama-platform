from base import *
from PIL import Image
im=Image.new('RGB',(1200,1020))
for i,k in enumerate(['palace','palacereverse','palaceincense','hallway','stonegate','courtyard']):
 f=Path(assets[reg['environments'][k]['master']['id']]['path'])
 print(k,Image.open(f).size)
 im.paste(Image.open(f).resize((600,340)),(600*(i%2),340*(i//2)))
im.save(w/'refs.jpg',quality=94)
