from shore import *
import cv2
def inspect_reel(movie):
 dur(movie,N)
 s=info(movie)
 h=sha(movie)
 print([(x.get('nb_frames'),x['codec_name'],x['duration'])for x in s],flush=True)
 rows=rd(room/'edit.json')['shots']
 assert len(rows)==238
 rows[-1]['stop']=N
 folder=screen/'_internal'/h[:12]
 folder.mkdir(exist_ok=True,parents=True)
 for v in rows:
  for point in ('frame','stop'):v[point]={10017:10002,10384:10381}.get(v[point],v[point])
 data=[(r['frame']+r['stop'])//2 for r in rows]
 points=[290,304,315,368,4087,4088,4102,4109,4110,4288,4289,4329,4331,4408,4413,14409,14412,14435,14450,14452,17562,17585,17593,17602]+[round(v*24)for v in [108.2,234.7,309.95,328,505,513,536.75,589.2,592.0,598.2,604,609]]
 reel=cv2.VideoCapture(str(movie))
 count=0;prev=None;black=[];flat=[];seen=0;lookup={}
 while reel.grab():
  ok,frame=reel.retrieve()
  assert ok
  if count in points:
   thumb=cv2.resize(frame,(384,216),interpolation=cv2.INTER_AREA)
   cv2.putText(thumb,str(count),(6,19),cv2.FONT_HERSHEY_SIMPLEX,.47,(135,255,219),1)
   lookup[count]=thumb
  if count in data:
   f=folder/('frame_%03d.jpg'%data.index(count));cv2.imwrite(str(f),cv2.resize(frame,(480,270),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,94])
  gray=cv2.cvtColor(cv2.resize(frame,(128,72)),cv2.COLOR_BGR2GRAY)
  if np.max(gray)<18 and 10<=count<N-21:black.append(count)
  if prev is not None and cv2.absdiff(prev,gray).mean()<.2:
   seen+=1
   if seen==17:flat.append(count)
  else:seen=0
  prev=gray;count+=1
 reel.release()
 assert count==N and len(lookup)==len(points)
 for k in range(3):
  cv2.imwrite(str(F/f'panel{k}.jpg'),np.vstack([np.hstack([lookup[p]for p in points[j:j+3]]) for j in range(k*12,k*12+12,3)]))
 assert len(list(folder.glob('frame_*.jpg')))==238
 print('decoded',count,'black',black[:5],'flat',flat[:10],flush=True)
 save(F/'verify.json',dict(sha=h,count=count,black=black,flat=flat,images=238,checks=points))
if __name__=='__main__':inspect_reel(F/'film.mp4')

