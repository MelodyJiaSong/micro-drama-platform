"""只读原图像素统计，用于指出需人工对比的机位，不生成、调色或覆盖任何图。"""
from catalog698 import *
from PIL import Image
import numpy as np
version=sys.argv[1];folder=R/version
site='yuhang'
def measure(path):
 meta=dict(file=path.as_posix(),sha256=sha(path))
 with Image.open(path)as pic:
  arr=np.asarray(pic)
  assert arr.dtype==np.uint8 and len(arr.shape)==3
  h,w,c=arr.shape
  meta.update(width=w,height=h,channels=c)
  rgb=arr[:,:,:3]
  pixels=rgb.reshape(-1,3)
  if c==4:
   solid=arr[:,:,3].reshape(-1)>239
   meta['solid']=round(float(np.mean(solid)),5);pixels=pixels[solid]
  # Exact arithmetic in sRGB display codes. Statistics are comparative,
  # not photometer readings. Do not normalise dark corners or clip whites.
  y=(pixels[:,0]*np.uint16(54)+pixels[:,1]*np.uint16(183)+pixels[:,2]*np.uint16(19))>>8
  q=np.cumsum(np.bincount(y,minlength=256))
  qs=[int(np.searchsorted(q,len(y)*k/100))for k in (1,5,25,50,75,95,99)]
  meta.update(luma=qs,black=round(float(q[4]/len(y)),6),white=round(1-float(q[250]/len(y)),6))
  m=np.logical_and(y>=32,y<=210)
  meta['meanRGB']=[round(float(x),2)for x in pixels[m].mean(axis=0)] if m.any()else []
  meta['bias']=round(meta['meanRGB'][0]-meta['meanRGB'][2],2)
  # Relative difference of the same room across angles. Keep it independent
  # of name and resolution to catch a reused or paired view with a new digest.
  idx=np.linspace(.05,.95,24)
  selected=rgb[(idx*(h-1)).astype(int)[:,None],(idx*(w-1)).astype(int)[None,:],:].astype('float32')
  matrix=selected.mean(axis=2)
  return meta,((matrix-matrix.mean())/max(.001,float(matrix.std()))).reshape(-1)
photos=[];sets={};summaries=[];pending=[]
for site,group in [('yuhang',read(folder/'selection.json')),('yuhang_after',read(folder/'variants.json')['yuhang_after'])]:
 for card,paths in group.items():
  members=sets[site+'/'+card]={}
  for name,path in zip(('front','reverse','side','wide','plan'),paths,strict=True):
   m,pic=measure(R/path)
   assert min(m['width'],m['height'])>=680
   if card in ('bed','store'):comparison=folder/'inspection'/('yuhang'if card=='bed'else 'yuhang_store')/(name+'.jpg')
   else:comparison=folder/'inspection'/(('plans_'if name=='plan'else 'house_')+site)/(card+'_'+name+'.jpg')
   tr={'photo':m}
   if comparison.exists() and comparison.stat().st_size>4000:
    tr['model']=measure(comparison)[0]
   else:pending.append((card,name))
   members[name]=tr;photos.append((site,card,name,pic))
  codes=[row['photo']['luma'][3]for a,row in members.items()if a!='plan']
  tint=[row['photo']['bias']for a,row in members.items()if a!='plan']
  print(site,card,'median',codes,'warmth',tint,flush=True)
matches=sorted([(round(float(np.dot(a[3],b[3])/a[3].size),4),*a[:3],*b[:3])for n,a in enumerate(photos)for b in photos[n+1:]if a[1:] and not(a[1:3]==b[1:3]and a[0]!=b[0])],reverse=True)
rows=[v['photo']for s in sets.values()for k,v in s.items()if k!='plan']
assert len(set(q['file'] for s in sets.values()for v in s.values()for q in [v['photo']]))==65
stats={k:round(float(z),6) for k,z in [('minimumWidth',min(a['width']for a in rows)),('minimumHeight',min(a['height']for a in rows)),('darkestMid',min(a['luma'][3]for a in rows)),('brightestMid',max(a['luma'][3]for a in rows)),('largestBlackShare',max(a['black']for a in rows)),('largestWhiteShare',max(a['white']for a in rows))]}
print('CLOSEST',matches[:3],flush=True);print(stats,flush=True);print('remaining',len(pending))
dest=R/(version+'_tone_preview.json') if pending else folder/'tone_evidence.json'
save(dest,dict(stats=stats,program=sha(Path(__file__)),sets=sets,mostSimilar=matches[:15],pending=pending,scope='RGB 编码值的亮度分位。相似只作提示。基准与变景的同机位按设计构图一致，另核对翻凳与杯碗。'))

