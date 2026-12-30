from replay import *
import numpy as np,struct,ctypes as c
from PIL import Image
p=walk.p
def mkf(k):
    d=(p/'run'/(k+'.mkf')).read_bytes()
    off=struct.unpack_from('<%dI'%(struct.unpack_from('<I',d)[0]//4),d)
    return [d[s:t]for s,t in zip(off,off[1:])]
codec=c.CDLL(str(p/'codec.dll'))
def dec(blob):
    n=struct.unpack_from('<I',blob)[0]
    dest=c.create_string_buffer(n+64)
    count=codec.YJ2_Decompress(blob+b'\0'*128,dest,n)
    assert count==n
    return dest.raw[:n]
def frame(d):
    if d[:4]==bytes((2,0,0,0)):d=d[4:]
    w,h=struct.unpack_from('<HH',d)
    x=np.zeros((h,w),np.uint8);y=np.zeros_like(x)
    ok=codec.bitmap(d,len(d),c.c_void_p(x.ctypes.data),c.c_void_p(y.ctypes.data),w,h,0,0)
    assert ok>=0
    return x,y>0
mgo=mkf('mgo');mapraw=mkf('map')
m1=np.frombuffer(dec(mapraw[1]),'<u4').reshape(128,64,2)
assert np.array_equal(m1,np.load(p/'walk/1.npy'))
pal=np.frombuffer(mkf('pat')[0][:768],np.uint8).reshape(-1,3)*4
ref=np.array(Image.open(root/'game/cross/04.png'))
out={'map_raw_matches_static_grid':True,'body_and_basin_sprite_matches':[]}
for code,x,y in [(48,176,132),(49,256,124)]:
    d=dec(mgo[code]);cnt=struct.unpack_from('<H',d)[0]
    offsets=[i*2 for i in struct.unpack_from('<%dH'%cnt,d)]
    results=[]
    for j,(s,t) in enumerate(zip(offsets,offsets[1:])):
        if s>=t:continue
        ids,mask=frame(d[s:t]);rgb=pal[ids];h,w=mask.shape
        for dy in range(-10,17):
            for dx in range(-3,4):
                i=x+dx-w//2; k=y+dy-h
                valid=np.max(np.abs(ref[k:k+h,i:i+w].astype(int)-rgb),axis=2)<=4
                results.append((float(valid[mask].mean()),j,i,k,w,h,int(mask[-8:].sum()),int((valid&mask)[-8:].sum())))
    r=max(results)
    print(code,r)
    out['body_and_basin_sprite_matches'].append(dict(zip(['matched','frame','left','top','width','height','lower8_opaque_pixels','lower8_matching'],r),sprite=code))
out['source']={str(f):sha(f)for f in [p/'run/mgo.mkf',p/'run/map.mkf',p/'run/sss.mkf',p/'run/pat.mkf',p/'walk/1.npy',root/'game/cross/04.png']}
(root/'sprite_check.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),'utf8')

