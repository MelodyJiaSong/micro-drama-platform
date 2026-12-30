from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_line131'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take130'
B=E/'previews/ep03_lotus_lab130'
C=E/'previews/ep03_lotus_take131'; J=E/'previews/ep03_lotus_lab131'; t=read(T/'preview.json');b=read(B/'preview.json')
import numpy as np
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)
import cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(2)
d=read(C/'preview.json');assert d['sha256']==sha(d['video'])
gs=d['seedance']['groups']
zz=U/'assess';zz.mkdir(exist_ok=True)
info=[];jobs={};items=d['items']
for g in gs:
 p=Path(g['promptPath'])
 assert sha(p)==g['promptSha256'] and all(sha(x['path'])==x['sha256'] for x in g['inputs'])
 reg='raw' if g['id'].startswith('S') else 'cam'
 if reg=='raw':
  src=p.parent
  assert read(src/'manifest.json')['inputs']==g['inputs'] and read(src/'receipt.json')['prompt']==p.read_text(encoding='utf8')
 else:
  src=W/g['id']
  assert next(r for r in rows if r['group']==g['id'])['inputs']==g['inputs']
 for sh in g['shots']:
  idx=sh['item'];item=items[idx-1]
  a,z=round(item['t']*24),round(item['end']*24)
  key=item['key']
  refs=g['inputs'];r1=next((x for x in refs if x['name'].startswith('空景 ·')),None)
  r2=next((x for x in refs if x['tag']==sh['staging']['view']),None)
  info.append(dict(index=idx,key=key,at=item['t'],end=item['end'],title=item['title'],group=g['id'],layout=r1 and r1['path'],ref=r2 and r2['path']))
  for j,r in enumerate([.12,.52,.88]):
   k=a+min(z-a-1,int((z-a)*r));jobs[k]=(idx,j)
write(zz/'report.json',info)
v=cv2.VideoCapture(d['video'])
sheets={}
i=0
while v.grab():
 if i in jobs:
  idx,j=jobs[i];img=v.retrieve()[1]
  fn=zz/f'{idx:02}_{j}.jpg'
  cv2.imwrite(str(fn),img,[cv2.IMWRITE_JPEG_QUALITY,93])
  a=cv2.resize(img,(352,198),interpolation=cv2.INTER_AREA)
  if not j: sheet=np.full((6*228,3*352,3),25,'uint8') if (idx-1)%6==0 else sheet
  z=(idx-1)%6*228
  sheet[z+30:z+228,j*352:(j+1)*352]=a
  if not j:cv2.putText(sheet,f"{idx:02}   {info[idx-1]['key']}    {items[idx-1]['t']:.2f} s    {info[idx-1]['group']}",(6,z+21),0,.57,(211,233,245),1,cv2.LINE_AA)
  if j==2 and (idx%6==0 or idx==len(items)):
   cv2.imwrite(str(zz/f'g{(idx-1)//6}.jpg'),sheet[:z+228],[cv2.IMWRITE_JPEG_QUALITY,91])
 if i and i%720==0:print(i,flush=True)
 i+=1
v.release();print('OK',len(info),len(gs),i,sum(len(g['inputs']) for g in gs))