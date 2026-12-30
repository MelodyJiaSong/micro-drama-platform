"""Optimise only far / occluded geometry from the measured Blender set. No render, skeleton, or original image baked into the meshes."""
from common import *
from stage import U
import struct, shutil, numpy as np
def read(path):
 with path.open('rb') as f:
  for i in range(struct.unpack('<i',f.read(4))[0]):
   name=f.read(struct.unpack('<i',f.read(4))[0]).decode()
   r,g,b,n,m=struct.unpack('<3fii',f.read(20))
   v=np.frombuffer(f.read(n*12),'<f4').reshape(n,3)
   t=np.frombuffer(f.read(m*12),'<i4').reshape(m,3)
   yield name,(r,g,b),v,t
def near(src):
 for name,rgb,v,t in read(src):
  role,mat=name.split('.',1)
  if len(t)>6000:
   x,h,y=v[t].mean(axis=1).T
   visible=(x<8.65)&(x>-22.6)&(y>-15)&(y<12)&(h>-1.7)
   # Only areas seen by the camera or casting into it. Keep sight through the doorway.
   if role in ('prop','inlay','soft','floor','wall'):
    visible&=(y<2.6)|(abs(x)<3.9)
   if role in ['soft','litter','roots','rootstone']:
    visible&=(y<1.35)&(x>-11.7)&(y>-11.2)
   if role=='soft':
    # Far grass beyond 5m is reduced by complete small elements when necessary.
    visible&=(x*x+(y+3.7)**2<82)
   t=t[visible]
   if not len(t):continue
   idx,inv=np.unique(t.ravel(),return_inverse=True)
   t=inv.reshape(-1,3).astype('<i4');v=v[idx]
  if role=='ground':rgb=(.151,.189,.093)
  if role=='soft':rgb=(.18,.26,.108)
  if mat in ('树皮','深木','腐木内层'):rgb=(.13,.09,.068)
  if role=='canopy' and mat!='树皮':rgb=(.105,.21,.09)
  yield name,rgb,v,t
def build():
 d=A/'temple_direct';q=get(d/'snapshot.json')
 assert q['source']==sha(H/'m11/temple.blend') and q['layout']==sha(H/'m11/temple_layout.json')
 assert sha(d/'temple.bytes')==q['bytesSha']
 file=d/'direct.bytes';ct=0
 rows={}
 with file.open('wb') as f:
  f.write(struct.pack('<i',0))
  for name,rgb,v,t in near(d/'temple.bytes'):
   b=name.encode();ct+=1
   f.write(struct.pack('<i',len(b))+b+struct.pack('<3fii',*rgb,len(v),len(t)))
   f.write(v.tobytes());f.write(t.tobytes())
   rows[name]=len(t)
  f.seek(0);f.write(struct.pack('<i',ct))
 doc=get(Z/'sources.json')
 g=doc['stage'][0]
 g['blender']['sha256']=q['source'];g['layout']['sha256']=q['layout']
 g['mesh']=q['file'];g['sha']=q['source'];g['bytesSha']=sha(file);g['parts']=rows
 print(g['bytesSha'],sum(rows.values()),[r for r in rows.items() if r[1]>48000])
 folder=U/'Assets/Resources'
 target=folder/'temple.bytes'
 assert target.resolve().is_relative_to(U.resolve())
 if not target.exists() or sha(target)!=g['bytesSha']:shutil.copyfile(file,target)
 g['textures']={}
 for tex in ['grass_bermuda_01_diff_1k.jpg','brown_mud_leaves_01_diff.jpg','rough_wood_diff.jpg','tree_bark_03_diff.jpg','rock_face_03_diff.jpg','moss_01_diff_1k.jpg']:
  assert sha(d/tex)==q['textures'][tex]
  shutil.copyfile(d/tex,folder/(tex+'.bytes'))
  g['textures'][tex]=q['textures'][tex]
 put(Z/'sources.json',doc)
 print('Direct stage ready')
if __name__=='__main__':build()
