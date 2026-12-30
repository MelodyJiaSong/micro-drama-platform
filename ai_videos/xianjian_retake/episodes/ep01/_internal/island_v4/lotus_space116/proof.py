import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).parent
t=json.loads((H/'stage.json').read_bytes())['shots']
for i in (0,32,64):
 m=Image.new('RGB',(1440,8*223),'#192c38');d=ImageDraw.Draw(m)
 for j,r in enumerate(t[i:i+32]):
  f=H/'views'/(r['shot']+'.png')
  if not f.exists():break
  im=Image.open(f);x=j%4*360;y=j//4*223
  m.paste(im.resize((357,201)),(x,y))
  d.text((x+4,y+202),str(j+i+1)+'  '+r['shot'],font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15),fill='#FFF3CD')
  cnt=dict((color,n) for n,color in im.convert('RGB').getcolors(200000))
  print(j+i+1,*[cnt.get(tuple(bytes.fromhex(b)),0)for b in ['2366CB','AC4241','455463','C78037']])
 m.resize((1200,1487)).save(H/('sheet%d.jpg'%i),quality=91)