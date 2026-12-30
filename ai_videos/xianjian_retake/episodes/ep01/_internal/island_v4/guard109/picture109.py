from base109 import *
import cv2
assert all(sha(F/k/'original.mp4')==rd(F/k/'video.json')['sha']for k in ['G07','G10'])
for grp,first,count in [('G10',1,210),('G11',211,120)]:
 ff('-framerate',30,'-start_number',first,'-i',G/'clean/%04d.jpg','-an','-frames:v',count,'-pix_fmt','yuv420p','-c:v','libx264','-crf',14,'-preset','veryfast','-threads',6,'-movflags','+faststart',W/(grp+'.mp4'))
def seq(file,i,j):
 c=cv2.VideoCapture(str(file));c.set(cv2.CAP_PROP_POS_FRAMES,i)
 for n in range(i,j):
  ok,a=c.read();assert ok,(i,j,n);yield a
 c.release()
def reel():
 yield from seq(orig['video'],0,1560)
 yield from seq(F/'G07/original.mp4',39,222)
 yield from seq(orig['video'],1743,2117)
 for n in range(168):
  q=round(n*30/24)
  yield cv2.imread(str(G/('wind'if q<155 else 'clean')/('%04d.jpg'%(q+1))))

 for n in range(96):
  q=210+round(n*30/24)
  yield cv2.imread(str(G/'clean'/('%04d.jpg'%(q+1))))
p=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-i',str(W/'premix.wav'),'-c:v','libx264','-preset','veryfast','-threads','7','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',str(W/'review.mp4')],stdin=sp.PIPE)
for num,frame in enumerate(reel()):
 assert frame.shape==(720,1280,3)
 p.stdin.write(frame.tobytes())
p.stdin.close();assert p.wait()==0 and num+1==2381
print(sha(W/'review.mp4'),num+1)

