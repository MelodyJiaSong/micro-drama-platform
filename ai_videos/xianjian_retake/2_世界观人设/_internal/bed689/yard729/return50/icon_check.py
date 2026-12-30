from play import *
import struct,ctypes,numpy as np
from PIL import Image
src=walk.p
codec=ctypes.CDLL(str(src/'codec.dll'))
def chunk(name,k):
 with (src/'run'/f'{name}.mkf').open('rb')as f:
  f.seek(4*k);start,end=struct.unpack('<2I',f.read(8))
  f.seek(start);return f.read(end-start)
def decompress(blob):
 n=struct.unpack_from('<I',blob)[0]; buf=ctypes.create_string_buffer(n+64)
 assert codec.YJ2_Decompress(blob+b'\0'*128,buf,n)==n
 return buf.raw[:n]
def sprites(i):
 buf=decompress(chunk('mgo',i)); total=struct.unpack_from('<H',buf)[0];chunks=[2*n for n in struct.unpack_from(f'<{total}H',buf)]
 for j,(st,ed) in enumerate(zip(chunks,chunks[1:])):
  if st>=ed:continue
  raw=buf[st:ed]
  if raw[:4]==bytes([2,0,0,0]):raw=raw[4:]
  x,y=struct.unpack_from('<HH',raw)
  colors=np.zeros((y,x),'u1');mask=np.zeros_like(colors)
  assert codec.bitmap(raw,len(raw),ctypes.c_void_p(colors.ctypes.data),ctypes.c_void_p(mask.ctypes.data),x,y,0,0)>=0
  yield j,palette[colors].astype('i2'),mask.astype(bool)
palette=np.frombuffer(chunk('pat',0)[:768],dtype='u1').reshape(-1,3)*4
map1=np.frombuffer(decompress(chunk('map',1)),dtype='<u4').reshape(128,64,2)
assert np.array_equal(map1,np.load(src/'walk/1.npy'))
events={e[0]:e for e in json.loads((W/'map.json').read_text('utf8'))['events']}
out={}
for scene in ['well/03','well/08','east/09','doorB/15']:
 loc=W/'game'/f'{scene}.png'
 frame=next(z for z in json.loads((loc.parent/'walk.json').read_text('utf8')) if z['frame']==loc.name)
 pic=np.array(Image.open(loc).convert('RGB'),dtype='i2')
 row={}
 for en in [86,87]:
  _,u,v,spr,*tail=events[en]
  x=160+int(16*(u-v))-frame['x'];y=100+int(8*(u+v))-frame['y']
  ranks=[]
  for j,rgb,mask in sprites(spr):
   h,w=mask.shape
   for a in range(x-w//2-3,x-w//2+4):
    for b in range(y-h-17,y-h+35):
     if not(0<=a<=320-w and 0<=b<=200-h):continue
     same=np.max(abs(pic[b:b+h,a:a+w]-rgb),axis=2)<=4
     ranks.append((float(np.mean(same[mask])),int(mask[-8:].sum()),int(np.sum((mask&same)[-8:])),j,[a,b,w,h]))
  if ranks:row[en]=max(ranks)
 out[scene]=row
print(out)
(W/'icon_check.json').write_text(json.dumps(dict(map_raw_equals_grid=True,sprite_hash=sha(src/'run/mgo.mkf'),codec=sha(src/'codec.dll'),legend=['match','last8opaque','matched_last8','frame','xywh'],observations=out),ensure_ascii=False,indent=1),'utf8')
