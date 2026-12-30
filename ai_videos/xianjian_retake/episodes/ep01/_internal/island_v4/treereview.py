from grovelook import *
from inkbank import stock
from scipy.signal import resample_poly
import soundfile as sf, zipfile, subprocess, os, copy
from guestcut import gain,fade
W=I/'reed4';Z=E/'previews/ep03_grove_shelter';S=E/'previews/ep03_grove_boards'
G=E/'previews/ep03_grove_playback'
M=rd(W/'plan.json')
lengths=[v['frames'] for v in M.values()];intro=63;N=sum(lengths)+24*(intro+37);sr=48000
assert lengths==[360,300,360,252,384,264]and not rd(W/'decision.json')['allow_submit']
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
def closing():
 archive=rd(W/'archive.json');rows=[];a=143*24
 for i,(num,d,name,detail)in enumerate([
 (3,66,'等它落定','先看叶甲伏地，确认它没再站起来。'),
 (4,75,'听见了什么','剑尖垂下。林中没有追声，只剩滴水。'),
 (5,65,'辨方向','他听了一会儿，向林子透亮的一边望去。'),
 (45,82,'找路','踏过树根，沿坡下的湿痕往前。'),
 (28,50,'鞋底沾泥','这段路越来越湿。'),
 (46,83,'走出树荫','穿过第一重枝叶，前面仍有一段路。'),
 (29,55,'擦过湿蕨','叶片在身后合上。水声从坡下传来。'),
 (25,124,'循着水声','人影沿小径渐远，留足走出密林的时间。'),
 (6,49,'堤岸','林路在石堤前收住。水在石墙的另一边。'),
 (8,50,'走到堤头','踏上石堤，这才看清前面的路断了。'),
 (10,41,'第一片荷叶','水面上浮着一片格外厚实的叶子。'),
 (11,38,'露珠','露水滚到叶缘，在水面打出一圈涟漪。'),
 (12,39,'抬眼','顺着水纹向更远处望去。'),
 (13,71,'雾里还有路','俯瞰荷叶间陆续消失在云雾里的路径。到此为止。')]):
  v=archive[str(num)];path=R/v['path']
  assert sha(path)==v['sha']
  use='review-only'
  chapter='s34walk'if i<8 else 's34'
  rows.append(dict(id='end'+str(i+1),chapter=chapter,t=a/24,end=(a+d)/24,shot='st'+str(i+1),title=('穿林'if i<8 else '荷阵')+' · '+name,note=detail,badge=f'{d/24:.2f} 秒',image=v['path'],referenceUse=use,flag='pending',subtitle='',referencePacks=[],frames=[dict(t=a/24,image=v['path'],original=v['path'],referenceUse=use)]))
  a+=d
 assert a==N and rows[8]['t']==168
 return rows
def embark():
 rows=closing()
 args=[];subs='';out=[]
 for i,it in enumerate(rows):
  p=R/it['image'];d=round((it['end']-it['t'])*24)
  assert p.suffix in ['.jpg','.png']and it['referenceUse']=='review-only'
  args+=['-threads',1,'-framerate',24,'-i',p]
  subs+=f'[{i}:v:0]scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop={d-1},trim=end_frame={d},settb=1/24,setpts=N[v{i}];'
  out.append(f'[v{i}]')
 subs+=''.join(out)+f'concat=n={len(rows)}:v=1:a=0,settb=1/24,setpts=N,format=yuv420p[v]'
 run(['-filter_complex_threads',2,*args,'-filter_complex',subs,'-map','[v]','-an','-r',24,'-threads:v',5,'-c:v','libx264','-crf',15,'-tune','stillimage','-preset','veryfast','-g',24,'-pix_fmt','yuv420p','after.mp4'])
 print('board',check(W/'after.mp4',37*24)['frames'])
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
  marks=[(-1.26,.32,.594),(3.49,1.57,.504)]
  def cover(t,at,agent):
   j=frame(t);X,Y,rad=marks[at];m=np.array([X,Y]);u=r[j,:2];v=agent[j,:2]-u
   z=(m-u)@v/(v@v);margin=rad-np.linalg.norm(u+z*v-m)
   assert .02<z<.97 and margin>.05,(k,t,z,margin)
   return dict(time=t,tree=at,intercept=float(z),coverMargin=float(margin))
  n['wood']=[]
  for X,Y,rad in marks:
   def clearance(q):
    return float(np.linalg.norm(q[...,:2]-[X,Y]-q[...,2:3]*[.023,0],axis=-1).min()-rad)
   margins={key:clearance(q)for key,q in [('head',head),('blade',blade),('base',r),('foot',feet)]}
   n['wood'].append(margins)
   assert margins['head']>.16 and min(margins.values())>.065,(k,margins)
  if k=='e':
   n['parry']=[float(gap(other)[j])for j in [129,288]]
   n['sidestep']=float(np.linalg.norm((r-sample('flank'))[197:218],axis=1).min())
   n['cover']=cover(8.96,0,sample('flank'))
   assert max(n['parry'])<.32 and n['sidestep']>1.1,n
  if k in 'fgc':
   path=np.load(W/k/'mats.npy',mmap_mode='r')
   def strand(id):
    z=np.stack([path[:,names.index('Tethers/'+id+str(j))]for j in range(20)],axis=1)
    return np.concatenate([z[:,:,:,3]+v*z[:,:,:,2]for v in [-.5,0,.5]],1)
   def deflect(id,t):
    z=strand(id);j=frame(t)
    d=float(np.linalg.norm(z[j,:,None]-blade[j],axis=-1).min())
    assert d<.117,(k,id,d)
    return d
   n['clear']={}
   for id in {'f':['bark','shut','brush','search','door'],'g':['after','riposte','blind'],'c':['caught','tail','last']}[k]:
    z=strand(id);mask=abs(z).sum((1,2))>0
    torso=r[:,None]+np.linspace(0,1,14)[None,:,None]*(head-r)[:,None]
    n['clear'][id]=float(np.linalg.norm(z[mask,:,None]-torso[mask,None],axis=-1).min())
    assert n['clear'][id]>.195,(k,n)
   if k=='f':
    n.update(cover=cover(4.167,1,other),deflect=deflect('search',11.92),duck=float(head[228,2]))
    assert n['duck']<.96
   elif k=='g':
    n.update(cover=[cover(4.55,0,other),cover(7.375,0,other)],deflect=deflect('riposte',10.084),wind=[1.54,6.07],distanceAtCast=separation(77),distanceInBrush=float(r[322,1]))
    assert n['distanceAtCast']>9 and n['distanceInBrush']>1.7
   else:
    n.update(cover=cover(.44,1,other),cut=deflect('caught',3.125),block=deflect('last',7.125),leapHeight=float(other[:,2].max()),rush=separation(111))
    assert n['leapHeight']>1.95 and n['rush']<2.31,n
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
   idx=frame(9.05)
   cylinder=np.load(W/k/'mats.npy',mmap_mode='r')[idx,names.index('Tethers/root')]
   centerline=cylinder[:,3]+np.linspace(-.40,.42,65)[:,None]*cylinder[:,2]
   n['root']=float(np.linalg.norm(blade[idx,:,None,:]-centerline,axis=2).min())
   assert n['start']>5 and n['root']<.133,n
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
