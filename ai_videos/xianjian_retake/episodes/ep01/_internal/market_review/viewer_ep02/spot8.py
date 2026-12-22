from watch8 import *
def frameset(name,sec,source=None,width=295,cols=4):
 cap=cv2.VideoCapture(str(f if not source else source)); out=[]
 for t in sec:
  pos=round(t*24)if isinstance(t,float)else t
  cap.set(1,pos);ok,p=cap.read();assert ok
  out.append(tile(p,pos,width))
 cap.release();save(name,out,cols)
if __name__=='__main__':
 frameset('porridge',[172.2,172.73,173.1,173.72,174.0,174.37,174.79,175.0,175.37,175.74,176.19,176.44])
 frameset('child',[119.15,119.54,119.86,120.05,122.08,122.4,122.75,123.1,128.1,128.48,128.74,128.94,129.1,129.22,129.4,129.6])
 frameset('collar',[93.0,154.3,167.63,179.49,184.4,189.86,203.1,206.5,217.48,218.28,225.9,228.6,237.4,257.1,276.6,290.0])
 frameset('end',[295.8,296.2,297.39,298.77,299.05,299.17,299.36,299.65,299.91,300.21,300.44,300.8,301.1,301.32,301.52,301.7])
