from base109 import *
import cv2
def sheet(ids,pic,width=328,n=4,src=W/'review.mp4'):
 cap=cv2.VideoCapture(str(src))
 stack=[];last=-100
 for t in ids:
  if t-last>100 or t<=last:cap.set(cv2.CAP_PROP_POS_FRAMES,t)
  else:
   for _ in range(t-last-1):cap.grab()
  ok,a=cap.read();assert ok,t
  last=t
  a=cv2.resize(a,(width,int(width*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(a,str(t),(3,16),0,.48,(0,0,0),3);cv2.putText(a,str(t),(3,16),0,.48,(255,255,255),1)
  stack.append(a)
 while len(stack)%n:stack.append(stack[-1]*0)
 cv2.imwrite(str(W/(pic+'.jpg')),np.vstack([np.hstack(stack[j:j+n])for j in range(0,len(stack),n)]))
 cap.release()
if __name__=='__main__':
 sheet([1440,1491,1540,1559,1560,1575,1583,1619,1636,1644,1651,1660,1688,1722,1742,1743,1764,1817,1849,1883,1908,1930,1953,1954],'around')
 sheet([2004,2066,2101,2116,2117,2144,2165,2182,2190,2210,2227,2248,2249,2273,2284,2285,2294,2301,2311,2317,2320,2324,2355,2380],'after')
 sheet(list(range(0,1440,38)),'first',270,5)

