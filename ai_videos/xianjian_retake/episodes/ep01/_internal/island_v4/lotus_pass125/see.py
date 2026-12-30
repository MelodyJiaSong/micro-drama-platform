import cv2,numpy as np
from pathlib import Path
H=Path(__file__).parent
lst=[2321,2331,2341,2357,2358,2374,2386,2387,2409,2432,2433,2454,2475,2859,2871,2880,3509,3522,3524,3530,3547]
def im(f):
 a=cv2.imread(str(H/'both'/f'f{f:04}.png')) if (H/'both'/f'f{f:04}.png').exists() else None
 return cv2.putText(cv2.resize(a[:,:960],(376,212)) if a is not None else np.zeros((212,376,3),np.uint8),str(f),(5,22),0,.55,(20,250,255))
cv2.imwrite(str(H/'cut.jpg'),np.vstack([np.hstack([im(j)for j in lst[i:i+3]])for i in range(0,len(lst),3)]))
