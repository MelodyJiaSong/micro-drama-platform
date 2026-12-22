from spot8 import *
def compare(name,times,width=330):
 out=[]
 cap=cv2.VideoCapture(str(f))
 for t in times:
  pos=round(t*24)
  c=max((x for x in d['edits'] if x['start']<=pos),key=lambda x:x['start']);a=cv2.VideoCapture(str(c['source']))
  a.set(1,pos-c['start']+c['frames'][0]);ok,im=a.read();assert ok;out.append(tile(im,pos,width));a.release()
  cap.set(1,pos);ok,im=cap.read();assert ok;out.append(tile(im,pos,width))
 cap.release();save(name,out,4)
compare('flips',[168.125,179.05,182.72,185.89,232.44,306.47])
compare('reframe',[287.0,289.58,289.7,291.0,296.8,298.57,298.8,299.04,299.18,300.0])
frameset('moments',[123.15,127.52,127.71,129.73,131.66,133.12,133.58,136.51,219.1,220.7,222.05,225.31,227.91,229.2,229.85,230.28,245.6,249.55,252.71,305.96])
frameset('cash',[274.25,275.97,278.25,279.71,280.3,281.06,282.12,283.36,284.3,285.17,285.37,285.83])
frameset('more',[0.41,3.35,12.22,13.45,13.52,15.77,22.62,24.45,27.2,32.39,41.2,47.1,50.4,54.12,59.8,63.53,67.3,71.76,74.0,78.0])

