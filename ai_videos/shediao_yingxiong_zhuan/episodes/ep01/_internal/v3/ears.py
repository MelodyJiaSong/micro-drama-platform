from edition import *
import numpy as np
import sys,math
W=E/'cue/_internal/v3/field'
A=48000
def selections():
 return {p.parent.name:get(p) for p in sorted(W.glob('*/receipt.json'))}
def read_audio(p,d=0,t=0):
 seq=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1']
 if d:seq+=['-ss',str(d)]
 seq+=['-i',str(p)]
 if t:seq+=['-t',str(t)]
 seq+=['-map','0:a:0','-vn','-ar',str(A),'-ac','2','-f','f32le','pipe:1']
 a=np.frombuffer(sp.check_output(seq),dtype='<f4')
 return a.reshape(-1,2)
def edit_wav(a,p):
 sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-ar',str(A),'-ac','2','-f','f32le','-i','pipe:0','-c:a','pcm_s24le',p],check=True,input=a.astype('f').tobytes())
def getpeak(w):
 return np.max(abs(w))
def volume(a):
 z=a[:len(a)//960*960].reshape(-1,960*2);return np.sqrt(np.mean(z*z,axis=1)+1e-12)
def audition(name,tags,step):
 f=selections();buf=np.zeros((round(len(tags)*step*A),2),'f')
 for j,tag in enumerate(tags):
  item=tag.split('@')
  key=item[0]; meta=f[key];p=R/meta['file'];assert sha(p)==meta['sha256']
  full=read_audio(p);rms=volume(full);pos=int(np.argmax(rms));sec=pos*.02
  start=max(0,min(len(full)/A-step+.18,sec-.48)) if len(item)<2 else float(item[1])
  parts=full[int(start*A):int((start+step-.13)*A)]
  fade=min(2304,len(parts)//10);env=np.ones((len(parts),1),'f')
  env[:fade,0]=np.linspace(0,1,fade)
  env[-fade:,0]=np.linspace(1,0,fade)
  lo=round(j*step*A)
  buf[lo:lo+len(parts)]=parts*env*min(.75/getpeak(parts),.107/(max(1e-6,np.mean(volume(parts)**2))**.5))
  louds=[]
  for idx in np.argsort(rms)[::-1][:512]:
   if not any(abs(idx-y)<12 for y in louds):louds.append(idx)
   if len(louds)>=6:break
  print('%2d %s %.2f %.2f'%(j*step,key,len(full)/A,start),' '.join('%.2f'%(i*.02)for i in louds[:5]))
 edit_wav(buf,V/'qc'/(name+'.wav'))
if __name__=='__main__':audition(sys.argv[1],sys.argv[3:],float(sys.argv[2]))