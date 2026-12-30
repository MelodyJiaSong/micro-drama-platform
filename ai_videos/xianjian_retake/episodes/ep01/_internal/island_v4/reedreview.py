from grovelook import *
from inkbank import stock
from scipy.signal import resample_poly
import soundfile as sf, zipfile, subprocess, os, copy
from guestcut import gain,fade
W=I/'reed1';Z=E/'previews/ep03_grove_motion';S=E/'previews/ep03_grove_boards'
G=E/'previews/ep03_grove_playback'
M=rd(W/'plan.json')
lengths=[v['frames'] for v in M.values()];N=sum(lengths);sr=48000
assert lengths==[324,348,384,288]and not rd(W/'decision.json')['allow_submit']
def url(folder):return '/episode-preview?path='+rel(folder)
def run(a):subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',*map(str,a)],cwd=W,check=True)
def check(v,n,audio=False):
 m=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,codec_type,avg_frame_rate,duration','-of','json',v]))['streams']
 assert (len(m)==2)==audio and m[0]['codec_type']=='video' and m[0]['width']==1280 and m[0]['height']==720 and m[0]['avg_frame_rate']=='24/1' and int(m[0]['nb_frames'])==n
 if audio:assert abs(float(m[1]['duration'])-n/24)<.022
 cap=cv2.VideoCapture(str(v),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3]);ct=0
 while cap.grab():
  ok,p=cap.retrieve();assert ok and np.ptp(p[::13,::13,0])>30
  ct+=1
 cap.release();assert ct==n
 return dict(sha=sha(v),frames=ct,streams=m)
def review():
 y=np.zeros((N*2000,2),'f')
 cues=[]
 def put(tag,s,t,lv,l=.006,r=.064):
  if s.ndim==1:s=np.stack([s,s],axis=1)
  i=round(t*sr);piece=y[i:i+len(s)];q=s[:len(piece)].copy()
  dur=len(q)/sr
  piece+=fade(q,min(l,.38*dur),min(r,.46*dur))*gain(q,lv)
  cues.append((tag,t,lv))
 def music(idx,t,d,l,r,level):
  f=next(v for v in rd(I/'rim/score.json')['score']if v['n']==idx)
  q=R/f['file'];assert sha(q)==f['sha']
  a,h=sf.read(q,always_2d=True,dtype='float32');a=resample_poly(a,sr,h,axis=0)
  put('track '+str(idx),a[:round(d*sr)],t,level,l,r)
 music(37,3.044,33.707,.022,.078,-25.6);music(37,36.692,6.336,.077,1.88,-26.95)
 music(77,43.62,12.38,.45,1.86,-25.25)
 put(255,stock(255)[:sr*4],41.26,-38.6,1.29,1.5)
 def fc(offset,events):
  for n,t,db in events:
   effect=stock(n)
   if n==261:effect=effect[:round(sr*(.67 if offset==28 else .415))]
   put(n,effect,offset+t,db-{69:6,70:6,68:6,261:5.8,219:2,258:3,15:1.6,256:3}.get(n,0),.008,.144 if n==261 else .072)
 fc(0,[(69,.2,-37),(103,.12,-34),(135,1.939,-25),(219,3.16,-22),(15,3.877,-15),(92,4.032,-22),(94,4.49,-26),(219,7.32,-21),(1,7.74,-24),(92,8.115,-26),(94,8.65,-25),(37,8.918,-21),(91,9.222,-18),(186,9.425,-22),(94,11.39,-30),(94,11.95,-30),(256,12.04,-36)])
 fc(13.5,[(258,.52,-23),(261,1.68,-24),(1,2.141,-19),(92,2.586,-24),(1,3.737,-20),(261,4.148,-21),(92,4.512,-20),(91,4.788,-21),(37,6.279,-21),(261,6.571,-18),(94,7.56,-27),(94,8.409,-24),(94,8.919,-26),(1,9.145,-19),(15,9.431,-16),(1,10.491,-20),(15,10.90,-17),(92,11.153,-21),(94,11.719,-27),(94,12.327,-27),(94,12.885,-26)])
 fc(28,[(258,.859,-25),(103,1.415,-29),(101,3.107,-20),(92,3.709,-21),(103,4.389,-23),(101,4.458,-22),(261,6.601,-21),(91,7.349,-21),(256,8.31,-37),(94,9.749,-25),(94,10.24,-26),(94,10.766,-26),(94,11.27,-25),(94,11.79,-25),(37,12.307,-19),(91,12.58,-17.8),(261,12.651,-21.2),(186,13.24,-21.8)])
 fc(44,[(255,.132,-36),(94,.538,-30),(94,1.131,-30),(94,1.729,-30),(94,2.312,-31),(70,3.749,-36),(78,5.025,-37),(255,6.72,-37),(68,8.438,-38)])
 sf.write(W/'review.wav',y,sr,subtype='FLOAT')
 wr(W/'cues.json',cues)
 (W/'chain.txt').write_text(''.join(f"file '{k}/frames.mp4'\nduration {v['frames']/24:.8f}\n" for k,v in M.items()),encoding='utf8')
 run(['-f','concat','-safe','0','-i','chain.txt','-i','review.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-19:TP=-2.5:LRA=11,aresample=48000,apad,atrim=end_sample=2688000,asetpts=N/SR/TB','-c:a','aac','-b:a','224k','-movflags','+faststart','sequence.mp4'])
 print('mix complete',flush=True)
def actcheck():
 reports={}
 for k in 'abcd':
  db=rd(W/k/'poses.json');assert len(db)==M[k]['frames']
  sample=lambda v:np.array([r[v]for r in db])
  hand=sample('hand');head=sample('head');tip=sample('point')
  blade=hand[:,None]+np.linspace(.118,1,57)[None,:,None]*(tip-hand)[:,None]
  other=sample('foe')
  feet=sample('skeleton')[:,:,:3]
  def gap(v):return np.linalg.norm(blade-v[:,None],axis=2).min(1)
  n=reports[k]=dict(weaponLength=float(np.median(np.linalg.norm(tip-hand,axis=1))),minTipHeight=float(tip[:,2].min()),headMargin=float(gap(head).min()),feetZ=float(feet[:,:,2].min()))
  assert np.max(abs(np.linalg.norm(tip-hand,axis=1)-.912))<1e-5 and n['minTipHeight']>0 and n['headMargin']>.151 and n['feetZ']>=0,n
  if k!='d':
   n['treeClearance']=float(np.linalg.norm(head[:,:2]-[-1.26,.32],axis=1).min()-.594-.128)
   assert n['treeClearance']>.03,n
  if k=='a':
   n.update(block=float(gap(other)[93]),strike=float(gap(other)[221]),dodge=float(np.linalg.norm((sample('base')-other)[184:198],axis=1).min()))
   assert n['block']<.33 and n['strike']<.17 and n['dodge']>.84,n
  if k=='b':
   path=np.load(W/k/'mats.npy',mmap_mode='r');names=rd(W/k/'keys.json')
   def dist(id,idx):
    points=np.stack([path[idx,names.index('Tethers/'+id+str(j)),:,3]for j in range(20)])
    return float(np.linalg.norm(points[:,None]-blade[idx],axis=2).min())
   n['cut']=min(dist('snare',f)for f in [156,157,158]);n['parry']=min(dist('reply',f)for f in [261,262,263])
   n['ankle']=float(np.linalg.norm(path[118,names.index('Tethers/loop1'),:,3]-np.asarray(db[118]['foot'])))
   assert n['cut']<.115 and n['parry']<.17 and n['ankle']<.16,n
  if k=='c':
   n['separation']=float(np.linalg.norm(sample('base')[120,:2]-other[120,:2]));n['fork']=float(np.linalg.norm(sample('wood')[184]-other[184]))
   cylinder=np.load(W/k/'mats.npy',mmap_mode='r')[302,rd(W/k/'keys.json').index('Tethers/root')]
   centerline=cylinder[:,3]+np.linspace(-.40,.42,65)[:,None]*cylinder[:,2]
   n['root']=float(np.linalg.norm(blade[302,:,None,:]-centerline,axis=2).min())
   assert n['separation']>7.99 and n['fork']<.77 and n['root']<.133,n
  if k=='d':
   n['maxFootTravelAfterStop']=float(np.ptp(feet[57:],axis=0).max());n['endCameraHeight']=float(rd(W/k/'camera.json')['frames'][-1][2])
   assert n['maxFootTravelAfterStop']<.01 and n['endCameraHeight']>5.4
   assert not any(v.startswith(('Leaf/','Tethers/'))for v in rd(W/k/'keys.json'))
  print(k,n,flush=True)
 wr(W/'movement.json',reports)
def inspect():
 proofs={}
 for k,rec in M.items():
  for name in (['frames','top']if k!='d'else ['frames']):
   proofs[k+name]=check(W/k/(name+'.mp4'),rec['frames'])
   print(k,name,'frames checked',flush=True)
 proofs['all']=check(W/'sequence.mp4',N,True)
 wr(W/'mechanical.json',proofs)
if __name__=='__main__':
 if 'mix'in sys.argv:review()
 actcheck()
 if 'qc'in sys.argv:inspect()

