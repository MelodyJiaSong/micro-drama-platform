from scout import *
from concurrent.futures import ThreadPoolExecutor
U=I/'first_light';U.mkdir(exist_ok=True)
def ref(s,g,k):return next((E/f'scenes/s{s}/groups/g{g}/资料包').glob(f'0{k}_*.png'))
ix=rd(I/'index.json')
pins=dict(face=ref(32,1,2),actor=ref(32,1,3),sailor=ref(31,2,2),shore=ref(31,1,3),idol=ref(34,1,7),maze1=ref(34,1,1),maze2=ref(34,1,2))
for k in ['wood1','wood2','wood3','wood4','p29','p30','c72','c73','attack72','attack73','boat1','boat2','boat3','boat4','tide1']:
 pins[k]=R/ix[k]['path']
def sheet(paths,which,cols=4,w=241,h=143):
 m=Image.new('RGB',(w*cols,h*math.ceil(len(paths)/cols)),'#1a1a1a');draw=ImageDraw.Draw(m)
 for j,(k,p)in enumerate(paths.items()):
  img=Image.open(p);img.thumbnail((w-2,h-17));a=j%cols*w;b=j//cols*h;m.paste(img,(a,b));draw.text((a+2,b+h-16),k,fill='white')
 m.save(U/(which+'.jpg'),quality=91)
if __name__=='__main__':sheet(pins,'pins');print(U)
