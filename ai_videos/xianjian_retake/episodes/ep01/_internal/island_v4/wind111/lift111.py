from common111 import *
from mix111 import *
from scipy.interpolate import PchipInterpolator
from film111 import pickup
import cv2
clip=pickup/'fixed.mp4'
assert sha(pickup/'original.mp4')==read(pickup/'video.json')['sha'] and probe(clip)['streams'][0]['r_frame_rate']=='24/1'
# Retain full speed on both ends of the thrust, shorten just the still part of the intake.
ids=np.array([*range(6,21),22,24,27,32,35,37,*range(38,53)])
assert len(set(ids))==36
c=cv2.VideoCapture(str(clip))
p=sp.Popen(['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-s','1280x720','-pix_fmt','bgr24','-r','24','-i','-','-pix_fmt','yuv420p','-c:v','ffv1','-threads','4',pickup/'lift.mkv'],stdin=sp.PIPE)
for i in range(ids[-1]+1):
 assert c.grab()
 if i in ids:p.stdin.write(c.retrieve()[1].tobytes())
c.release();p.stdin.close();assert not p.wait()
s=samples(pickup/"original.mp4");a=s[ix(6/24):ix(6/24)+ix(.82)].copy();b=s[ix(53/24)-ix(.84):ix(53/24)].copy()
y=np.zeros((72000,2),'f');y[:len(a)]+=fade(a,.012,.16);y[-len(b):]+=fade(b,.16,.02)
sf.write(W/'lift.wav',y,SR,subtype='FLOAT')
save(W/'sel.json',dict(ranges=[[1,0,36,1],[2,8,43,1]],split=2125,gain=-21.7,onset=.11,wind=1.32,sourceFrames24=ids.tolist(),source=sha(clip),render=sha(pickup/'lift.mkv')))
print(ids)
