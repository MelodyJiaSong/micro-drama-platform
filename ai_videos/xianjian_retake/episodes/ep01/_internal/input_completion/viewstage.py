from base import *
from PIL import Image,ImageStat,ImageDraw
S=art/'_internal/stages'
imgs=sorted(S.glob('*/*.png'));print(len(imgs))
views=[f for f in imgs if f.name.endswith('_front.png')]
m=Image.new('RGB',(1200,1400));bad=[]
for f in imgs:
 im=Image.open(f).convert('RGB');sd=ImageStat.Stat(im.convert('L')).stddev[0]
 if sd<8:bad.append((f.name,round(sd)))
 if f not in views:continue
 i=views.index(f);x=i%8*150;y=i//8*105
 m.paste(im.resize((150,84)),(x,y));ImageDraw.Draw(m).text((x,y+85),f.name[:-10])
print('bad',bad[:15]);m.save(w/'st.jpg',quality=87)
