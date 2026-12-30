from core import *
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
def desc(p):
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
 v,a=info[0],info[1]
 assert v['codec_type']=='video'and a['codec_type']=='audio'
 assert v['width']==(1920 if p.name=='paired.mp4'else 960) and v['height']==540
 assert int(v['nb_frames'])==4542 and v['r_frame_rate']=='24/1'
 assert abs(float(a['duration'])-4542/24)<.026 and abs(float(v['duration'])-4542/24)<.026
 return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a','-c','copy','-f','hash','-']).strip().decode()
def levels():
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(H/'review.mp4'),'-map','0:a','-ac','1','-ar','12000','-f','f32le','-'])
 y=np.frombuffer(raw,dtype='<f4');levels=[]
 for row in shots:
  part=y[(row['a']-1)*500:row['b']*500]
  levels.append([row['n'],round(float(10*np.log10(1e-10+(part*part).mean())),2)])
 return levels
a=desc(H/'review.mp4');b=desc(H/'paired.mp4');assert a==b
def resize(frame):
 return cv2.resize(frame,(192,108),interpolation=cv2.INTER_AREA)
def err(l,r):
 return float(cv2.absdiff(l,r).mean())
reader1=cv2.VideoCapture(str(H/'paired.mp4'));reader2=cv2.VideoCapture(str(H/'review.mp4'))
probes={row['mid']for row in shots}|{r['a']for r in shots}|{r['b']for r in shots}|set(range(3209,3218))
frames=[];scene=[];j=0;past=None;low=10000;high=0
with ThreadPoolExecutor(3)as ex:
 checks={i:ex.submit(lambda x:[resize(cv2.imread(str(pp(x,k))))for k in [False,True]],i)for i in probes}
 for i in range(1,4543):
  ok,dual=reader1.read();ok2,film=reader2.read();assert ok and ok2,i
  left,right=resize(dual[:,:960]),resize(dual[:,960:]);film=resize(film)
  level=film.mean();low=min(low,level);high=max(high,level)
  assert 12<level<246 and film.std()>4,(i,level)
  diff=err(left,film);assert diff<3.7,(i,diff)
  if i in probes:
   lc,rc=checks[i].result()
   l=err(left,lc);r=err(right,rc)
   assert max(l,r)<5 and err(left,right)>6,(i,l,r)
   frames.append([i,round(l,3),round(r,3)])
  if i==shots[j]['a']:scene.append([])
  elif past is not None:scene[-1].append(err(film,past))
  past=film
  if i==shots[j]['b']:j+=1
reader1.release();reader2.release()
assert j==88
rms=levels()
report=dict(master=sha(H/'review.mp4'),paired=sha(H/'paired.mp4'),sameAudio=a,frames=4542,range=[float(low),float(high)],pairChecks=frames,volume=rms,motion=[(s['n'],round(float(np.mean(r)),4),round(float(max(r)),3))for s,r in zip(shots,scene)])
assert max(x[1]for x in rms)>-38 and min(x[1]for x in rms)>-78,rms
write(H/'check.json',report)
print('DECODE OK',len(frames),'probes',max(max(r[1:])for r in frames),'mean abs. Low movement:',sorted(report['motion'],key=lambda q:q[1])[:4], 'min level',min(rms,key=lambda q:q[1]))
