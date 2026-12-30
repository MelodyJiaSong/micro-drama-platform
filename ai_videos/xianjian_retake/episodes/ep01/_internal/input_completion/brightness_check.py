from base import *
from PIL import Image
import statistics as s
rows=[]
for k,v in reg['environments'].items():
 c=v['comparison']
 paths=[assets[a['id']]['path'] for a in (v['master'],c['unityRender'],c['blenderRender'])]
 def y(p):
  with Image.open(p) as img:return img.convert('RGB').resize((1,1)).getpixel((0,0))
 def val(p):
  r,g,b=y(p);return round(.2126*r+.7152*g+.0722*b,1)
 mat=(Path('C:/workspace/XianjianEnvironmentLab/Assets/Matched')/k/'Surface.mat').read_text()
 rows.append([*map(val,paths),'_EMISSION' in mat,'m_LightmapFlags: 4' in mat])
 if k=='palace':print(k,rows[-1])
print([s.mean(x) for x in zip(*rows)],sum(b<a for a,b,*_ in rows))
