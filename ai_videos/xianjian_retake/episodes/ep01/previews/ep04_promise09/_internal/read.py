from pathlib import Path
from PIL import Image, ImageDraw
import json
w=Path(__file__).parent
e=w.parents[2]
j=json.loads((e/'previews/ep04_arc_v8/audio_preview.json').read_text('utf8'))
frames=[f for i in j['items'] for f in i['frames']]
art=e.parents[1]/'2_世界观人设'
refs=[]
for n in [66,67,78,79,60,59,57,6,61]:
 p=next((art/'background/yuhang').glob(f'bg{n}_*'));refs.append(p/(p.name+'.png'))
for n in [1,34,35,29,2,3,4,5]:
 refs.extend((art/'characters').glob(f'c{n}_*/views/*_views.png'))
for name,paths,cols,width in [('boards',[f['image'] for f in frames],8,138),('refs',refs,4,240)]:
 h=int(width*.57);sheet=Image.new('RGB',(cols*width,((len(paths)+cols-1)//cols)*h))
 for k,p in enumerate(paths):
  if not Path(p).is_file():print(p);continue
  im=Image.open(p); im.thumbnail((width,h)); sheet.paste(im,(k%cols*width,k//cols*h))
 sheet.save(w/(name+'.jpg'))
print([p.name for p in refs])
