from pathlib import Path
import json,hashlib,sys
from PIL import Image
import numpy as np
from math import sqrt
base=Path(__file__).resolve().parents[2]
dr=Path(__file__).resolve().parent
key='shuiyue' if dr.name=='hallway01' else 'shuiyue_after'
read=lambda p:json.loads(Path(p).read_bytes())
kit=read(base/'kits'/(key+'_hallway.json'))
m=read(kit['layout']['path'])
a=read(dr/'independent.json')
def run(im,p):
 h,w=im.shape[:2];y=round(p*h);line=im[y-1:y+2,:,:].astype('float32').mean(axis=0)
 R,G,B=line.T
 red=(R>G*1.20)&(R>B*1.08)&((R-G)>8)
 ids=np.where(red)[0]
 ranges=[]
 if ids.size==0:return []
 for seg in np.split(ids,np.where(np.diff(ids)>4)[0]+1):
  if len(seg)>12 and seg[0]<w*.6 and seg[-1]>w*.4:ranges.append([y,int(seg[0]),int(seg[-1]),round((int(seg[-1])-int(seg[0])+1)/w,4)])
 return ranges
r={}
for name in ['front','reverse','side','wide','plan']:
 z={}
 for field in ['views','comparisons']:
  path=list(kit['cameras']['hallway'][field].values())[['front','reverse','side','wide','plan'].index(name)]['path']
  img=np.asarray(Image.open(path).convert('RGB'));z[field]=[run(img,p) for p in [.44,.5,.55,.6,.66,.7,.75,.8,.9,.95]]
 z['testCorners']=a['views'][name]['testCorners']
 r[name]=z
r['altar']={}
for name in ['front','wide','side']:
 eye=m['hallway']['views'][name]['eye']
 for anchor in ('古铜坐像','供案'):
  pt=m['palace']['anchors'][anchor][1:]
  y=4.48
  x=eye[0]+(pt[0]-eye[0])*(y-eye[1])/(pt[1]-eye[1])
  y2=8.96
  x2=eye[0]+(pt[0]-eye[0])*(y2-eye[1])/(pt[1]-eye[1])
  r['altar'][name+anchor]=dict(eye=eye,target=pt,beamProjectedX=round(x,4),northProjectedX=round(x2,4),through=abs(x)<1.207 and abs(x2)<1.245)
r['objects']={}
for k,v in read(dr/'corridor-objects.json').items():
 if k.startswith(('二道梁','金边长毯','南廊进殿','印痕','外带','鞋','泥','足','黄叶','落叶','踩','残叶','叶落','枯叶','叶痕')): r['objects'][k]=v
(drp:=dr/'visual-check.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf-8')
print(key,r['altar']['wide古铜坐像'],r['front']['views'],r['front']['comparisons'],r['plan']['views'],r['plan']['comparisons'])
print('object',list(r['objects'])[:24])
