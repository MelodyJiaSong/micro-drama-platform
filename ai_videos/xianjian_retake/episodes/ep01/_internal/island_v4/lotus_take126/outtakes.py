from plates import *
old=I/'lotus_take115'
use=read(old/'edit35/cut.json')['slots']
def strip(note,path,points):
 c=cv2.VideoCapture(str(path));imgs=[]
 for n in points:
  c.set(1,int(n));ok,v=c.read()
  if not ok:break
  v=cv2.resize(v,(208,117),interpolation=cv2.INTER_AREA)
  cv2.rectangle(v,(0,0),(100,15),(0,0,0),-1)
  cv2.putText(v,note+' '+str(int(n)),(1,12),0,.379,(246,246,246),1,cv2.LINE_AA)
  imgs.append(v)
 c.release()
 return np.hstack(imgs)
def oldsheet(a,b,tag):
 groups=[]
 for s in use[a:b]:
  groups.append(strip(s['key'],s['source'],np.linspace(0,s['srcEnd']-2,16)[:8]))
  groups.append(strip(s['key'],s['source'],np.linspace(0,s['srcEnd']-2,16)[8:]))
 cv2.imwrite(str(W/(tag+'.jpg')),np.vstack(groups))
if __name__=='__main__':oldsheet(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
