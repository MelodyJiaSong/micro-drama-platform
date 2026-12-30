from select_inn import *
def sheet():
 cap=cv2.VideoCapture(str(S));data=[]
 for k in range(144):
  ok,z=cap.read()
  a=cv2.resize(z[184:420,300:662],(137,89),interpolation=cv2.INTER_AREA)
  cv2.putText(a,str(k),(1,16),0,.42,(0,245,252),1)
  data.append(a)
 cv2.imwrite(str(B/'lips.jpg'),np.vstack([np.hstack(data[j:j+12])for j in range(0,len(data),12)]))
 seq=[]
 for f in [source('g3'),*sorted((E/'scenes/s2/groups/g4/renders').rglob('*.mp4'))]:
  c=cv2.VideoCapture(str(f));size=int(c.get(7));print(f.name,size,c.get(5));c.release()
  seq.append((f,np.linspace(1,size-3,10).astype(int)))
 si.grid('other',seq,205,5)
if __name__=='__main__':sheet()
