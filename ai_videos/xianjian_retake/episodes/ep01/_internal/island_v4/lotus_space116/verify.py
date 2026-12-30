from compose import *
import numpy as np
from PIL import Image
x=read(V/'preview.json')
def rawa(name):
 return sp.check_output(['ffmpeg','-loglevel','error','-i',name,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip()
print('audio',rawa(d['video']),rawa(x['video']))
assert rawa(d['video'])==rawa(x['video'])==rawa(str(F/'mix.m4a'))
pr=sp.Popen(['ffmpeg','-loglevel','error','-i',x['video'],'-an','-vf','scale=128:72','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
errors=[];frame=0
for j,i in enumerate(x['items'],1):
 src=np.array(Image.open(card(j)).convert('RGB').resize((128,72)),dtype=np.int16)
 stop=round(i['end']*24)
 while frame<stop:
  a=np.frombuffer(pr.stdout.read(128*72*3),dtype=np.uint8).reshape(72,128,3)
  errors.append((float(np.abs(a-src).mean()),frame,j));frame+=1
assert not pr.stdout.read() and pr.wait()==0
print('frames',frame,'worst',max(errors));assert max(errors)[0]<5
dump(L/'encoded.json',dict(sha256=x['sha256'],frames=frame,max_rgb_mae=max(errors),audio=rawa(d['video'])))
