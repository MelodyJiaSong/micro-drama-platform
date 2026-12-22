import play as r
import numpy as np,cv2,json
w=r.base;names=json.loads((w/'keys.json').read_text())
only=[k for k,v in enumerate(names)if v.startswith('01_Jian/')]
r.tr=np.zeros((1,len(names),3,4),'f4')
ref=r.obj if hasattr(r,'obj') else np.load(w/'mats.npy')
pos=ref[117,names.index('01_Jian/BLADE')]
for k in only:
 a=ref[117,k]
 r.tr[0,k,:3,:3]=pos[:,:3].T@a[:,:3]
 r.tr[0,k,:3,3]=pos[:,:3].T@(a[:,3]-pos[:,3])
r.init(1920,1080)
for n,eye,aim,l,roll in [('profile',(-.12,-2.25,4.47),(-.153,0,0),42,-.31),('detail',(-1.99,-.94,1.34),(-1.174,0,0),50,.37)]:
 r.cam=np.array([[*eye,*aim,l,roll,*aim]],'f4')
 im=r.render(0)
 cv2.imwrite(str(w/(n+'.jpg')),cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,98])

