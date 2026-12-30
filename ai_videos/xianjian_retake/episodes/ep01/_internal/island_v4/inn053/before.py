from base53 import *
import cv2,numpy as np
p=read(E/'previews/ep01_threshold_cut/preview.json')
s={x['shot']:x for x in p['items']}
pics=[]
for k,b in zip(keys,P['items']):
 f=cv2.resize(cv2.imread(s[b['key']]['image']),(340,192),interpolation=cv2.INTER_AREA)
 cv2.putText(f,k,(8,21),0,.64,(255,255,255),2,cv2.LINE_AA);pics.append(f)
cv2.imwrite(str(W/'before.jpg'),np.vstack([np.hstack(pics[n:n+4])for n in range(0,28,4)]),[1,95])
