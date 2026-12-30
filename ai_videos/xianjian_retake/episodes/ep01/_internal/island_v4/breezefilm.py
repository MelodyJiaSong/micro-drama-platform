from breezesound import *
import cv2
def render_movie():
 clips=sources()
 assert len(clips)==37
 (cut/'order.txt').write_text('\n'.join("file '"+str(f.as_posix())+"'"for a,b,f in clips),'utf8')
 film=cut/'master.mp4'
 vf="settb=1/24,setpts=N,setsar=1,subtitles=zh.ass,fade=in:0:10,fade=out:17569:24,format=yuv420p"
 run(['-f','concat','-safe',0,'-threads',4,'-i','order.txt','-i','live.m4a','-vf',vf,'-map','0:v','-map','1:a','-c:v','libx264','-threads',7,'-preset','veryfast','-crf','15','-g','42','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','copy','-movflags','+faststart','-progress','joined.txt',film],cut)
 dur(film,17594)
 print('film',sha(film),flush=True)
def changes(filename):
 data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','4','-i',filename,'-an','-filter_threads','2','-vf','crop=1280:560:0:80,scale=80:36:flags=area','-f','rawvideo','-pix_fmt','gray','-'])
 views=np.frombuffer(data,np.uint8).reshape(-1,36,80)
 assert len(views)==17594
 diff=np.abs(views[1:].astype('f')-views[:-1]).mean(axis=(1,2))
 flag=np.where(diff<.52)[0];long=[]
 for p in np.split(flag,np.where(np.diff(flag)!=1)[0]+1):
  if len(p)>=17:long.append([int(p[0]),int(p[-1])])
 peaks=[j+1 for j in range(1,len(diff)-1)if diff[j]>19 and diff[j]>diff[j-1]*1.7 and diff[j]>diff[j+1]*1.7]
 flash=[j for j in range(1,len(views)-1)if np.mean(views[j])>217]
 black=np.where(views.std(axis=(1,2))<2)[0]
 problems=[int(t)for t in black if 10<t<17569]
 return dict(holds=long,cuts=peaks,light=flash,flat=problems)
def mapping():
 file=cut/'master.mp4';digest=sha(file)
 analysed=changes(file)
 print('qc',len(analysed['cuts']),len(analysed['flat']),len(analysed['holds']),flush=True)
 save(cut/'analysis.json',analysed)
 captions=rd(cut/'cues.json')
 markers=[]
 for j,item in enumerate(master['items']):
  src=sequence[j];a,b=src['first'],src['stop'];limit=min(14,max(1,(b-a)//3))
  if src.get('offset',0):
   candidates=[n for n in analysed['cuts']if abs(n-a)<=limit and n>markers[-1]['frame']+6]
   if candidates:a=min(candidates,key=lambda t:abs(t-a))
  markers.append(dict(frame=a,chapter=item['chapter'],shot=item['shot'],title=item['title'],src=src.get('replace') or src['keep']['path']))
 for j,x in enumerate(markers):
  x['stop']=markers[j+1]['frame']if j+1<len(markers)else 17594
  assert x['frame']<x['stop']
  x['words']=' '.join(c[2]for c in captions if c[0]*24<x['stop'] and c[1]*24>x['frame'])
 save(cut/'points.json',dict(sha=digest,shots=markers))
 if len(analysed['flat'])>0:print('review flat frames',analysed['flat'][:10])
 print('markers',len(markers),flush=True)
def frames():
 movie=cut/'master.mp4';o=rd(cut/'points.json');assert sha(movie)==o['sha']
 dest=cut/'thumb';dest.mkdir(exist_ok=True)
 pts={int((r['frame']+r['stop'])/2):j for j,r in enumerate(o['shots'])}
 shots=[]
 p=subprocess.Popen(['ffmpeg','-v','error','-threads','4','-i',str(movie),'-filter_threads','2','-vf','scale=480:270','-f','rawvideo','-pix_fmt','bgr24','pipe:1'],stdout=subprocess.PIPE)
 for i in range(17594):
  f=p.stdout.read(480*270*3);assert len(f)==480*270*3
  if i in pts:
   j=pts[i];path=dest/(str(j)+'.jpg')
   cv2.imencode('.jpg',np.frombuffer(f,np.uint8).reshape(270,480,3))[1].tofile(str(path));shots.append((str(j)+' '+o['shots'][j]['title'],path))
 p.stdout.close();assert p.wait()==0 and len(shots)==238
 for i in range(0,len(shots),30):grid('production45/assembly/look_'+str(i//30),shots[i:i+30],5,233,131)
if __name__=='__main__':
 if 'inspect'in sys.argv:mapping();frames()
 else:
  arrange(keys)
  cuewords()
  mix()
  render_movie()
  mapping()
  frames()
