from contact import *
for key,picks in [('altar', list(range(393,450))+[450,452,453]),('forest',list(range(1900,1923))+[1925,1930,1935,1945,1950,1965,1989]+list(range(1990,2005))+[2006,2007,2065,5335,5340,5345,5350,5355,5360,5390,5410,5440,5465,5475,5605])]:
 p=b/key
 rows=list(csv.DictReader((p/'scan.csv').open()))
 cap=cv.VideoCapture(str(p/'play.mp4'),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
 out=[];num=0
 for idx in picks:
  row=rows[idx]
  f=math.ceil(int(row['ms'])/20)
  if f-cap.get(cv.CAP_PROP_POS_FRAMES)>300 or f<cap.get(cv.CAP_PROP_POS_FRAMES):cap.set(cv.CAP_PROP_POS_FRAMES,f)
  while cap.get(cv.CAP_PROP_POS_FRAMES)<f:cap.grab()
  ok,frame=cap.read();assert ok
  a=np.zeros((220,320,3),np.uint8);a[20:]=frame[::2,::2]
  cv.putText(a,f'{idx} {row["ms"]} +{row["delta_ms"]}',(4,15),cv.FONT_HERSHEY_SIMPLEX,.5,(40,220,255),1,cv.LINE_AA)
  out.append(a)
  if len(out)==20:
   cv.imencode('.jpg',np.vstack([np.hstack(out[k:k+4]) for k in range(0,len(out),4)]),[cv.IMWRITE_JPEG_QUALITY,95])[1].tofile(r/f'{key}_x{num}.jpg')
   out=[];num+=1
 print(key,num,flush=True);cap.release()
