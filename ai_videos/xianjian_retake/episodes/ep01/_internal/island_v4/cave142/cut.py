from src import *
import numpy as np
movie=(b/'movie.py').read_text('utf-8-sig')
dur=sum(z-a+1 for _,a,z,f in cuts)/24
def pcm(f):return np.frombuffer(run('-i',f,'-vn','-ar','48000','-ac','2','-f','f32le','-'),np.float32).reshape(-1,2)
exec(movie[movie.index("base=g/"):movie.index("first=pcm")])
first=np.fromfile(b/'mix.f32','<f4',count=168*4000).reshape(-1,2)
mix=np.zeros((round(dur*48000),2),'f')
exec(movie[movie.index('start=round(6.64'):movie.index('count=0')])
mix[:len(first)]=first
assert corr>.98
idx=0;out=w/'frames';out.mkdir(exist_ok=True)
for key,lo,hi,f in cuts:
 if key in ['6b','8b','9b']:
  j={'6b':0,'8b':2,'9b':3}[key]
  hit=read(b/'beats.json')[j]['arrive']+(idx+1-lo)/24
  count=j+1
  exec('if True:\n'+movie[movie.index('   t=round((effects'):movie.index('assert count==')])
 for n in range(lo,hi+1):
  idx+=1;target=out/f'f{idx:04}.jpg'
  if not target.exists():os.link(b/f'edition/f{n:04}.jpg',target)
mix*=min(1,.86/np.max(np.abs(mix)))
mix.tofile(w/'mix.f32')
aud=q/'read.wav';vid=q/'orchard.mp4'
run('-f','f32le','-ar','48000','-ac',2,'-i',w/'mix.f32',aud)
run('-framerate',24,'-start_number',1,'-i',out/'f%04d.jpg','-i',aud,'-frames:v',idx,'-pix_fmt','yuv420p','-c:v','libx264','-crf',15,'-preset','veryfast','-threads',8,'-c:a','aac','-b:a','224k','-movflags','+faststart',vid)
print(idx,dur,sha(vid))
for j,(key,lo,hi,f) in enumerate(cuts,1):
 root=q/'_internal'/('ST'+key.upper());root.mkdir(exist_ok=True,parents=True)
 run('-framerate',24,'-start_number',lo,'-i',b/'edition/f%04d.jpg','-frames:v',hi-lo+1,'-pix_fmt','yuv420p','-c:v','libx264','-crf',16,'-preset','veryfast','-threads',6,'-movflags','+faststart',root/'motion.mp4')
 shutil.copyfile(w/f's{j:02}.jpg',root/'pose.jpg')
