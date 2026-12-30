from grovelook import *
from inkbank import stock
from scipy.signal import resample_poly
import soundfile as sf, zipfile, subprocess, os, copy
from guestcut import gain,fade
W=I/'reed3';Z=E/'previews/ep03_grove_rapids';S=E/'previews/ep03_grove_boards'
G=E/'previews/ep03_grove_playback'
M=rd(W/'plan.json')
lengths=[v['frames'] for v in M.values()];intro=63;N=sum(lengths)+24*intro;sr=48000
assert lengths==[360,300,360,252,384,264,600,288]and not rd(W/'decision.json')['allow_submit']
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

def scene():
 return [i for i in rd(S/'preview.json')['items']if i['chapter']=='s31']
def embark():
 rows=scene()
 assert len(rows)==26 and rows[-1]['end']==intro
 args=[];subs='';out=[]
 for i,it in enumerate(rows):
  p=R/it['image'];d=round((it['end']-it['t'])*24)
  assert p.suffix=='.png'and it['referenceUse']=='review-only'
  args+=['-threads',1,'-framerate',24,'-i',p]
  subs+=f'[{i}:v:0]scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop={d-1},trim=end_frame={d},settb=1/24,setpts=N[v{i}];'
  out.append(f'[v{i}]')
 subs+=''.join(out)+f'concat=n={len(rows)}:v=1:a=0,settb=1/24,setpts=N,format=yuv420p[v]'
 run(['-filter_complex_threads',2,*args,'-filter_complex',subs,'-map','[v]','-an','-r',24,'-threads:v',5,'-c:v','libx264','-crf',15,'-tune','stillimage','-preset','veryfast','-g',24,'-pix_fmt','yuv420p','shore.mp4'])
 print('board',check(W/'shore.mp4',intro*24)['frames'])
def actcheck():
 reports={}
 for k in M:
  db=rd(W/k/'poses.json');assert len(db)==M[k]['frames']
  sample=lambda v:np.array([r[v]for r in db])
  hand=sample('hand');head=sample('head');tip=sample('point')
  blade=hand[:,None]+np.linspace(.118,1,57)[None,:,None]*(tip-hand)[:,None]
  other=sample('foe')
  feet=sample('skeleton')[:,:,:3]
  def gap(v):return np.linalg.norm(blade-v[:,None],axis=2).min(1)
  n=reports[k]=dict(weaponLength=float(np.median(np.linalg.norm(tip-hand,axis=1))),minTipHeight=float(tip[:,2].min()),headMargin=float(gap(head).min()),feetZ=float(feet[:,:,2].min()))
  assert np.max(abs(np.linalg.norm(tip-hand,axis=1)-.912))<1e-5 and n['minTipHeight']>0 and n['headMargin']>.151 and n['feetZ']>=0,n
  if k not in 'hd':
   n['treeClearance']=float(np.linalg.norm(head[:,:2]-[-1.26,.32],axis=1).min()-.594-.128)
   assert n['treeClearance']>.03,n

  names=rd(W/k/'keys.json')
  # 'hook0' through 'hook19' make the articulated vine in G. A broken bough would use a central fork and a pair of prongs.
  assert not any(x.startswith(('Funnel/','Tethers/fork','Tethers/hook-')) or 'leafflight' in x for x in names)
  if any(x.startswith('Tethers/hook') for x in names):
   assert k=='g' and all('Tethers/hook'+str(j) in names for j in range(20))
  def frame(t):return round(t*24)
  def separation(idx):return float(np.linalg.norm((sample('base')-other)[idx,:2]))
  r=sample('base')
  n['metres']=float(np.linalg.norm(np.diff(r[:,:2],axis=0),axis=1).sum())
  n['speedMax']=float(np.linalg.norm(np.diff(r,axis=0),axis=1).max()*24)
  still=[float(np.linalg.norm(np.diff(r[i:i+31,:2],axis=0),axis=1).sum())for i in range(len(db)-30)]
  n['minMovement_1s25']=min(still)
  if k in 'efgh':
   assert n['metres']>20 and n['minMovement_1s25']>.48,n
  if k=='e':
   n['parry']=[float(gap(other)[j])for j in [129,288]]
   n['sidestep']=float(np.linalg.norm((r-sample('flank'))[197:218],axis=1).min())
   assert max(n['parry'])<.32 and n['sidestep']>1.1,n
  if k in 'fg':
   path=np.load(W/k/'mats.npy',mmap_mode='r')
   def line(id):return np.stack([path[:,names.index('Tethers/'+id+str(j)),:,3] for j in range(20)],1)
   n['clear']={}
   for tag in (['thump','high','leap','snapback','cutoff']if k=='f'else ['seal','hook','third','stake','wide']):
    a=line(tag);mask=abs(a).sum((1,2))>0
    n['clear'][tag]=float(np.linalg.norm(a[mask,:,None]-(r[:,None]+np.linspace(0,1,10)[None,:,None]*(head-r)[:,None])[mask,None],axis=3).min())
    if tag in ['high','third']:
     n['guardContact']=float(np.linalg.norm(a[mask,:,None]-blade[mask,None],axis=3).min())
    if tag=='leap':n['soleOverVine']=float(feet[204,:,2].min()-a[204,:,2].max())
   if k=='f':assert n['soleOverVine']>.18,n
   if k=='g':
    n['leapHeight']=float(other[:,2].max())
    assert n['leapHeight']>2.9 and separation(104)>2.1,n
   assert min(n['clear'].values())>.218 and n['guardContact']<.157,n
  if k=='h':
   n['walkSeconds']=len(db)/24
   assert 30<n['metres']<40 and n['walkSeconds']==25 and not any(v.startswith(('Leaf/','Tethers/','Basin/pad','Basin/bend'))for v in names),n
  if k=='a':
   n.update(front=separation(0),flank=float(np.linalg.norm((np.array(db[0]['flank'])-np.array(db[0]['base']))[:2])),block=float(gap(other)[frame(3.58)]),thrust=float(gap(other)[frame(5.57)]),strike=float(gap(other)[frame(9.49)]),dodge=float(np.linalg.norm((sample('base')-other)[200:214],axis=1).min()))
   lens=rd(W/k/'camera.json')['frames']
   def project(x,v):
    loc=np.array(v[:3]);z=np.array(v[3:6])-loc;z/=np.linalg.norm(z)
    u=np.cross(z,[0.,0.,1.]);u/=np.linalg.norm(u)
    return 640+1280*v[6]/36*np.dot(x-loc,u)/np.dot(x-loc,z)
   n['scoutSpacingPx']=float(min(abs(project(np.array(r['foe']),v)-project(np.array(r['flank']),v))for r,v in zip(db[:72],lens)))
   assert n['scoutSpacingPx']>118,n
   assert n['front']>5 and n['flank']>7 and n['block']<.33 and n['thrust']<.1 and n['strike']<.17 and n['dodge']>.84,n
   assert all(x in names for x in ['Leaf/frontheart','Leaf/flankheart'])
  if k=='b':
   path=np.load(W/k/'mats.npy',mmap_mode='r')
   def line(id):return np.stack([path[:,names.index('Tethers/'+id+str(j)),:,3]for j in range(20)],axis=1)
   def dist(id,idx):
    return float(np.linalg.norm(line(id)[idx,:,None]-blade[idx],axis=2).min())
   n['cut']=min(dist('snare',f)for f in range(108,111));n['distance']=separation(1)
   n['ankle']=float(np.linalg.norm(path[86,names.index('Tethers/loop1'),:,3]-np.asarray(db[86]['foot'])))
   n['parries']={id:dist(id,idx) for id,idx in [('snap',25),('flick',62),('reply',188)]}
   n['highMiss']=float(np.linalg.norm(line('secondary')-head[:,None],axis=2).min())
   # Use the endpoint of the tapered last section, not its midpoint.
   tipM=path[:,names.index('Tethers/rib19')];end=tipM[:,:,3]+tipM[:,:,2]*.5
   chest=sample('base')*.572+head*.428
   hits=np.where((np.linalg.norm(end-chest,axis=1)<.188)&(np.arange(len(db))>189))[0]
   n['hitFrames']=hits.tolist()
   n['retreat']=float(sample('base')[196,0]-sample('base')[219,0])
   assert n['cut']<.115 and max(n['parries'].values())<.17 and n['ankle']<.16 and n['distance']>7 and n['highMiss']>.22,n
   assert 0<len(hits)<=4 and max(hits)-min(hits)+1==len(hits) and n['retreat']>1.64,n
  if k=='c':
   n.update(start=separation(0),separation=separation(100),spellFX='Seedance only',axis='vertical')
   idx=frame(8.83)
   cylinder=np.load(W/k/'mats.npy',mmap_mode='r')[idx,names.index('Tethers/root')]
   centerline=cylinder[:,3]+np.linspace(-.40,.42,65)[:,None]*cylinder[:,2]
   n['root']=float(np.linalg.norm(blade[idx,:,None,:]-centerline,axis=2).min())
   assert n['start']>8 and n['separation']>10 and n['root']<.133,n
  if k=='d':
   n['maxFootTravelAfterStop']=float(np.ptp(feet[57:],axis=0).max());n['endCameraHeight']=float(rd(W/k/'camera.json')['frames'][-1][2])
   assert n['maxFootTravelAfterStop']<.01 and n['endCameraHeight']>5.4
   assert not any(v.startswith(('Leaf/','Tethers/'))for v in rd(W/k/'keys.json'))
  print(k,n,flush=True)
 wr(W/'movement.json',reports)
def inspect():
 proofs={}
 for k,rec in M.items():
  for name in (['frames','top']if k not in 'hd'else ['frames']):
   proofs[k+name]=check(W/k/(name+'.mp4'),rec['frames'])
   print(k,name,'frames checked',flush=True)
 proofs['all']=check(W/'sequence.mp4',N,True)
 wr(W/'mechanical.json',proofs)

if __name__=='__main__':
 actcheck()
 if 'intro'in sys.argv:embark()
 if 'qc'in sys.argv:inspect()
