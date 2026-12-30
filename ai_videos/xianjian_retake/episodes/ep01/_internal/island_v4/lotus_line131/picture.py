from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_line131'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take130'
B=E/'previews/ep03_lotus_lab130'
C=E/'previews/ep03_lotus_take131'; J=E/'previews/ep03_lotus_lab131'; t=read(T/'preview.json');b=read(B/'preview.json')
import numpy as np
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)
import cv2
from fractions import Fraction as F
# The old close-up reaches the back of his head at frame 861. Cut while still looking at the platform.
v=t['video']
assert sha(v)==t['sha256']
assert sha(W/'M020/original.mp4')==read(W/'M020/video.json')['sha']
run(['-i',v,'-map','0:v','-frames:v','853','-c:v','copy',U/'before.mp4'])
run(['-ss','38.0','-i',v,'-map','0:v','-c:v','copy',U/'after.mp4'])
def pipe():
 return sp.Popen(['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','5','-preset','veryfast','-crf','13','-g','24','-force_key_frames','0.375,1.958333',str(U/'mid.mp4')],stdin=sp.PIPE)
ps=pipe()
try:
 for p,a,e in [(I/'lotus_take115/edit35/picture.mp4',878,887),(I/'lotus_take115/edit35/picture.mp4',899,937),(W/'M020/original.mp4',7,19)]:
  cap=cv2.VideoCapture(str(p));cap.set(1,a)
  for i in range(a,e):
   ok,x=cap.read(); assert ok and x.shape==(720,1280,3)
   if p.name=='original.mp4':
    x=cv2.transform(x,np.float32([[.963,.033,.013],[.040,.910,.045],[.027,.034,.950]]))
   ps.stdin.write(x.tobytes())
  cap.release()
finally:ps.stdin.close();assert ps.wait()==0
(U/'s.ffconcat').write_text(f"ffconcat version 1.0\nfile before.mp4\nduration {853/24:.8f}\nfile mid.mp4\nduration {59/24:.8f}\nfile after.mp4\n",'utf8')
run(['-f','concat','-i',U/'s.ffconcat','-c:v','copy',U/'picture.mp4'])
def check(p):
 return sorted([(int(a[0]),a[1])for s in sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_data_hash','sha256','-show_entries','packet=pts,data_hash','-of','csv=p=0',str(p)]).decode().splitlines()if (a:=s.split(','))])
old=check(v);new=check(U/'picture.mp4')
print(len(new),flush=True)
assert len(old)==len(new)==4170 and [q for q,h in new]==list(range(0,4170*512,512))
assert old[:853]==new[:853] and old[912:]==new[912:]
write(U/'picture.json',dict(previous=t['sha256'],video=sha(U/'picture.mp4'),reencoded=[853,912],silentReaction=[829,862],leaf=[862,900],broughtForward=[7,19],identical=4111))
print('valid')