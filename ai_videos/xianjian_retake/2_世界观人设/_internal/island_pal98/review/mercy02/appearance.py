from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n',encoding='utf-8',newline='\n')
kitpath=root/'kits/v2'/f"{os.environ['KIT_NAME']}.json"
import numpy as np
from PIL import Image
k=read(kitpath)
projcam=k['cameras']['mercy']
def stats(A):
 x=A.astype(np.float32)
 y=x@np.array([.2126,.7152,.0722])
 return {'pixels':int(y.size),'medRGB':[float(q)for q in np.percentile(x.reshape(-1,3),50,axis=0)],'p5_p50_p95':np.round(np.percentile(y,[5,50,95]),2).tolist(),'sigma':round(float(y.std()),3),'dark_frac_le3':round(float((y<=3).mean()),7),'white_frac_ge252':round(float((y>=252).mean()),7)}
def roi(im,box):
 x,y,x1,y1=box
 return {'box':box,**stats(im[y:y1,x:x1,:])}
regions={
 '正向':({'水面':[305,475,545,590],'胸腹':[806,145,860,309],'基台':[622,571,712,605],'叶片':[1201,609,1273,628],'远景':[1011,241,1270,283]}, {'水面':[159,379,327,445],'胸腹':[554,195,596,305],'基台':[414,471,470,498],'叶片':[879,468,936,479],'远景':[803,218,1043,272]}),
 '反向':({'水面':[1071,400,1303,519],'后衣':[800,180,876,440],'远景':[160,199,551,301]}, {'水面':[751,444,959,516],'后衣':[550,211,604,392],'远景':[757,224,1006,301]}),
 '侧向':({'水面':[380,479,658,576],'侧衣':[913,138,956,325],'叶片':[1036,660,1110,697],'远景':[379,169,656,230]}, {'水面':[704,385,980,454],'侧衣':[566,205,603,357],'叶片':[533,550,577,560],'远景':[688,177,902,305]}),
 '广角空间总览':({'水面':[720,609,1038,756],'胸腹':[414,150,470,276],'远景':[1142,151,1452,252]}, {'水面':[553,467,717,577],'胸腹':[351,238,383,302],'远景':[486,146,740,220]}),
 '俯视布局':({'水面':[1001,315,1360,712],'叶片':[548,308,596,356],'石台':[270,185,350,216]}, {'水面':[910,196,1112,500],'叶片':[580,248,621,293],'石台':[303,148,381,185]})}
r={'method':'8 bit sRGB, Yprime=0.2126R+0.7152G+0.0722B. ROI x0,y0,x1,y1 pixel, half-open. Matched content rather than registered pixels.','views':{},'details':{}}
for key,pair in regions.items():
 for grp,boxes in zip(('views','comparisons'),pair):
  ref=projcam[grp][key]
  with Image.open(ref['path']) as im:A=np.asarray(im.convert('RGB'))
  q={'path':ref['path'],'sha256':ref['sha256'],'full':stats(A),'regions':{n:roi(A,l)for n,l in boxes.items()}}
  r['views'].setdefault(key,{})[grp]=q
  print(key,grp,q['full']['p5_p50_p95'],q['full']['dark_frac_le3'],q['full']['white_frac_ge252'],[(n,d['medRGB'],d['p5_p50_p95'][1])for n,d in q['regions'].items()])
for key,ref in k['details'].items():
 with Image.open(ref['path']) as im:A=np.asarray(im.convert('RGB'))
 r['details'][key]=stats(A)
g=read(mine/'geometry.json')
for v,ns in g['materials'].items():
 if '石灰岩' in v:
  for n,node in ns.items():
   if node['type']in ('TEX_IMAGE','BSDF_PRINCIPLED','BUMP','MAP_RANGE','VECT_MATH'):print(n,node['image'] or '',[(i,b)for i,b in node['inputs']if i in ('Scale','Strength','To Min','To Max','Roughness','IOR','Distance','Normal','Vector')])
write('appearance.json',r)

