from base import *
from PIL import Image
im=Image.new('RGB',(1200,680))
for i,k in enumerate(['clearwell','poolside','pill','pillclose','vow','morning','inn','hall','loft','bed','kitchen','west','middle','sickbed','annex','lower']):
 f=Path(assets[reg['environments'][k]['master']['id']]['path'])
 print(k,Image.open(f).size)
 im.paste(Image.open(f).resize((300,170)),(300*(i%4),170*(i//4)))
im.save(w/'rest.jpg',quality=94)
