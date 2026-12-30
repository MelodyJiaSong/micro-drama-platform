from PIL import Image
from pathlib import Path
o=Path(__file__).resolve().parent;b=o.parent
files=[('loftAfter3/plan',(663,491,872,655)),('hallAfter4/plan',(596,347,763,501)),('hallAfter2/side',(697,510,965,667)),('hallAfter1/reverse',(900,435,1285,630)),('hallAfter1/front',(413,480,663,635)), ('loftAfter1/wide',(820,645,1190,845))]
m=Image.new('RGB',(1320,1160),'#333333')
for i,(f,r) in enumerate(files):
 im=Image.open(b/('photos/'+f+'.png')).crop(r);a=im.resize((660,380),resample=Image.Resampling.BILINEAR);m.paste(a,((i%2)*660,(i//2)*385))
m.save(o/'cupdetail.jpg',quality=96)
