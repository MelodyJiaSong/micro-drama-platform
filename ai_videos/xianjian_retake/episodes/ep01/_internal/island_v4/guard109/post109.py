"""林战本次剪辑回归。核查批准的连续原段、实交白模和接触顺序。动作可读性须另看合片。"""
from base109 import *
from tools import preview_handoff
from audio109 import integrated,samples,ix
import cv2
from sheet109 import sheet
d=rd(out/'preview.json');groups=d['seedance']['groups']
v=d['sha256'];result=dict(sha=v,handoff=preview_handoff.check(d))
def first(path,start):
 c=cv2.VideoCapture(str(path));assert c.isOpened()
 if start:c.set(cv2.CAP_PROP_POS_FRAMES,start)
 return c
def next_frame(c):
 ok,x=c.read();assert ok
 return x
def err(a,b):
 return np.mean(cv2.absdiff(cv2.resize(a,(320,180),interpolation=cv2.INTER_AREA),cv2.resize(b,(320,180),interpolation=cv2.INTER_AREA)))
def checks(src):
 c=first(src,1560);ref=first(F/'G07/original.mp4',39)
 e=[err(next_frame(c),next_frame(ref))for n in range(183)]
 c.release();ref.release()
 return dict(maximum=max(e),mean=np.mean(e),above=sum(int(k>5)for k in e))
old=checks(orig['video']);new=checks(d['video']);print('G07 old/new',old,new,flush=True)
assert old['above']>=15 and not new['above']
result.update(before=old,after=new)
b=rd(G/'blocking.json');hero={k:np.array(x)for k,x in b['hero'].items()}
hip=hero['hip'];air=hero['air'];hand=hero['hand'];blade=hero['tip']-hand
assert abs(np.linalg.norm(blade,axis=1)-.99).max()<1e-5
assert np.ptp(hip[:155,1])<.01 and np.max(air[:210])==0 and hip[80,0]-hip[124,0]>.5
assert blade[80:139,1].min()>.91 and abs(blade[80:139,2]).max()<.29
assert np.linalg.norm(hand[80:139]-hero['lh'][80:139],axis=1).max()<.15
for foe in b['foes'][:2]:
 assert np.ptp(foe['center'],axis=0).max()==0 and max(foe['height'])<.21
boss=b['foes'][2];center=np.array(boss['center']);relative=center-hand
along=np.clip(np.sum(relative*blade,axis=1)/(.99**2),0,1)
nearest=np.linalg.norm(relative-along[:,None]*blade,axis=1)
hit=np.flatnonzero(nearest[:260]<np.array(boss['width'])[:260]*.5)[0]
assert hit==254 and np.ptp(center[245:hit,0])<.001 and np.min(center[:330,0]-hip[:330,0])>1
assert air.argmax()==243 and air.max()>.75 and air[hit]>0 and air[255]==0 and np.all(air[255:]==0)
assert hero['tip'][243,2]>hero['head'][243,2] and hero['tip'][258,2]<hip[258,2]
assert boss['height'][295]<.4 and center[295,0]>center[hit,0]+1
result['motion']=dict(firstContact=int(hit),apex=float(air.max()),backward=float(hip[80,0]-hip[124,0]),lateral=float(np.ptp(hip[:155,1])),windSpeed=3.5/(81/30))
c=first(d['video'],2117);e=[]
for i in range(264):
 n=round(i*30/24)
 x=cv2.imread(str(G/('wind'if n<155 else 'clean')/('%04d.jpg'%(1+n))))
 e.append(err(next_frame(c),x))
assert not c.read()[0];c.release()
assert max(e)<4
result['previewDifference']=max(e)
for j,g in enumerate(groups[-2:]):
 p=g['inputs'][0];assert p['kind']=='video'
 c=first(p['path'],0);e=[]
 for t in range((210,120)[j]):
  n=t+j*210
  x=cv2.imread(str(G/'clean'/('%04d.jpg'%(1+n))))
  e.append(err(next_frame(c),x))
 assert not c.read()[0];c.release();assert max(e)<4
 result[g['id']]=dict(frames=len(e),cleanDifference=max(e),sha=p['sha256'])
a=samples(Path(d['video']));result['mix']=integrated(a)
assert result['mix']['peak']<0
oldvoice=samples(F/'G10/original.mp4')[ix(7.81):ix(8.31),0]
voice=a[ix(2117/24+5.5+7.81-164/24):,0][:len(oldvoice)]
r=np.corrcoef(oldvoice,voice)[0,1];print('dialogue',r)
assert r>.77;result['voiceCorrelation']=r
for n in ['played','web','nav']:
 z=rd(W/(n+'.json'));assert not z['errors']
 if n=='played':assert z['film']==v and z['metrics'][2]==2381
 if n=='web':assert z['sha']==v and len(z['inputs'])==77 and z['end']
 if n=='nav':assert all(j['nav'] for j in z['checks'])
# Pairs from actual delivered frames. Readers see the whole cut, not isolated key poses.
for page in range(0,len(d['items'])-1,10):
 frames=[]
 for shot in d['items'][page+1:page+11]:
  t=round(shot['t']*24);frames.extend([t-5,t-1,t,t+5])
 sheet(frames,'seams-%02d'%page,242,4,Path(d['video']))
save(W/'post.json',result);print(result)

