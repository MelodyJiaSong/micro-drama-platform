from base import *
import numpy as np,subprocess as sp,sys
def pcm(path,c=2):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',path,'-vn','-ac',str(c),'-ar','48000','-f','f32le','-']),np.float32).reshape(-1,c).copy()
def ix(t):return round(t*48000)
a=pcm(j['audio']);bed=pcm(e/'previews/ep04_arc_v3/_internal/review.m4a')
def patch(t,u):
 left=ix(t);right=ix(u);n=right-left
 f=np.interp(np.arange(n),[0,1800,n-1800,n-1],[0,1,1,0])[:,None]
 a[left:right]+=f*(bed[left:right]-a[left:right])
for k,t,u,length in [('050_4',189.7933,194.8,float(sys.argv[1])),('051_5',217.3173,223.6,float(sys.argv[2]))]:
 patch(t-.1,u)
 b=pcm(w/f'tails/{k}/{k}_s1.wav',1)[:ix(length)]
 if k=='050_4':b=np.concatenate([b[:ix(2.55)],np.zeros((ix(.32),1),np.float32),b[ix(2.55):]])
 if length>u-t-.1:
  b=np.frombuffer(sp.run(['ffmpeg','-v','error','-f','f32le','-ac','1','-ar','48000','-i','-','-af',f'atempo={length/(u-t-.15)}','-f','f32le','-'],input=b.tobytes(),stdout=sp.PIPE,check=True).stdout,np.float32).copy().reshape(-1,1)
 level=np.sqrt((b[:len(b)//480*480].reshape(-1,480)**2).mean(axis=1))
 b=np.tanh(b*.16/np.quantile(level,.89));b[-1800:]*=np.linspace(1,0,1800)[:,None]
 a[ix(t):ix(t)+len(b)]+=b
patch(238.64,239.30)
sp.run(['ffmpeg','-v','error','-y','-i',v,'-f','f32le','-ar','48000','-ac','2','-i','-','-map','0:v','-map','1:a','-c:v','copy','-af','alimiter=limit=0.88:level=false:latency=1','-c:a','aac','-b:a','256k','-t','251.5193','-movflags','+faststart',w/'review09.mp4'],input=a.tobytes(),check=True)

