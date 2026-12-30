"""低分辨率物体 ID 视锥测试，仅用来判读取景遮挡，绝不作定装。"""
from pathlib import Path
import sys,struct,zlib,json,math
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from sight729 import V,s,t,names,targets,test,d
from collections import Counter
folder=d/'diagnostics/masks';folder.mkdir(parents=True,exist_ok=True)
def cat(k):
 if k in ('陶盆','洗衣桶','洗衣盆','桶箍','箍','盆中水','汲水桶','盘绳','洗衣布','桶板缝','桶缝','井石苔痕','提梁','提梁铆钉'):return (203,119,47)
 if k in ('叠砌井砖','水面'):return (25,192,219)
 if k.startswith(('垂柳','春柳','柳','冠叶','樟','根须','曲木','巷尾乔木','檐外新柳','东边垂柳','井旁垂柳','树后密篁','翠竹','树池')):return (65,114,44)
 if k.startswith(('西舍','草苫','西门','苫檐')):return (183,163,68)
 if k in ('青石街砖','庭前灰缝'):return (52,53,65)
 if k in ('横匾','门石','门头挑梁','素纱灯'):return (254,72,72)
 return (136,129,120)
colors={k:cat(k.split('.')[0]) for k in set(names)}
def save(p,w,h,raw):
 def pack(k,b):return struct.pack('!I',len(b))+k+b+struct.pack('!I',zlib.crc32(k+b)&0xffffffff)
 p.write_bytes(b'\x89PNG\r\n\x1a\n'+pack(b'IHDR',struct.pack('!IIBBBBB',w,h,8,2,0,0,0))+pack(b'IDAT',zlib.compress(raw))+pack(b'IEND',b''))
def draw(label,eye,aim,lens,w=384,h=216):
 cam=V(eye);q=(V(aim)-cam).to_track_quat('-Z','Y')
 frame=bytearray();hits=Counter()
 for j in range(h):
  frame.append(0)
  for i in range(w):
   v=q@V(((i+.5-w/2)*36/w,(h/2-j-.5)*36/w,-lens))
   loc,no,idx,dist=t.ray_cast(cam,v.normalized())
   rgb=(240,247,255)
   if loc is not None:
    rgb=colors[names[idx]]
    hits[str(rgb)]+=1
    if dist<1.2:rgb=(241,21,128)
   frame.extend(rgb)
 save(folder/(label+'.png'),w,h,frame)
 return dict(name=label,eye=eye,aim=aim,lens=lens,objects=hits)
samples=[
 ((9.08,-24.99,3.48),(.088,-16.862,2.211),17.21),
 ((9.46,-25.309,3.157),(1.819,-17.087,2.62),15.713),
 ((8.13,-24.79,3.425),(.28,-16.629,2.824),16.824),
 ((10.263,-25.728,3.142),(1.05,-16.823,2.257),16.914),
 ((10.235,-24.497,2.854),(-.25,-16.36,2.401),16.177),
 ((8.86,-24.07,2.581),(1.272,-17.08,2.667),14.86),
 ((10.3,-25.4,7.87),(4.3,-16.32,2.22),18.051),
 ((6.4,-28.25,14.32),(3.1,-17.5,3.33),22.7),
 ((6.67,-26.12,3.056),(-1.083,-16.04,2.229),15.87),
 ((4.592,-25.808,2.26),(2.616,-13.22,3.327),15.88),
 ((5.01,-25.61,2.175),(3.35,-13.857,2.118),15.55),
 ((5.338,-25.38,1.984),(3.46,-13.624,2.465),14.873),
 ((3.402,-11.74,1.79),(2.771,-23.85,1.35),15.919),
 ((3.402,-12.191,1.662),(3.331,-23.637,1.446),18.85),
 ((3.471,-12.201,1.664),(3.136,-22.059,1.326),15.722),
 ((-.37,-23.476,1.656),(4.59,-15.361,2.18),14.618),
 ((1.134,-23.922,1.992),(5.664,-15.291,1.481),17.45),
 ((.436,-24.086,1.776),(6.451,-16.831,1.782),15.96)]
out=[]
for i,args in enumerate(samples):
 out.append(draw(str(i),*args))
 print('FRAME',i,flush=True)
(folder/'cameras.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
