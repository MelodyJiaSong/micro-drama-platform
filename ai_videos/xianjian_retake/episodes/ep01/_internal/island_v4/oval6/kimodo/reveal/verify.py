from present import K,R,freeze
import hashlib,numpy as np,json,cv2
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
bounds=[s for s in (K/'bounds.log').read_text('utf16').splitlines() if s.startswith(('tip range','lank range','rank range','head range','rwr range','lwr range'))]
assert len(bounds)==12 and all(s.endswith('out 0')for s in bounds),bounds
stats=dict(bounds=bounds)
ds=json.loads((K/'stage.json').read_text());m=np.load(K/'motion.npz')
for n,v in enumerate(['lank','rank']):
 xy=np.array([r[v][:2]for r in ds]);f=m['feet'][:,n,:];plant=(f[:-1,2]==0)&(f[1:,2]==0)&(np.abs(f[:-1,:2]-f[1:,:2]).max(1)<.000001)
 e=np.linalg.norm(np.diff(xy,axis=0),axis=1)[plant]
 stats[v]=dict(plantedFrames=int(plant.sum()),maxMotion=float(e.max()))
 assert e.max()<.002
for t in (198,444,1058,1142):
 i=round(t*1.6);dr=np.array(ds[i+2]['tip'])-ds[i-3]['tip']
 stats[f'edge{t}']=float(dr@ds[i]['edge']/np.linalg.norm(dr));assert stats[f'edge{t}']>.86
assert min(j['tip'][2]for j in ds)>.12
assert len(R)==60 and sum(len(r['foot'])for r in R)==28 and R[0]['f0']==0 and R[-1]['f1']==1920 and all(a['f1']==b['f0']for a,b in zip(R,R[1:]))
stats['wind']=(np.array(ds[round(862*1.6)]['root'])-ds[round(824*1.6)]['root']).tolist()
for r in R:
 for f in r['foot']:
  plant=m['feet'][:,f['leg'],:]
  a,b=int(f['off']*1.6),int(np.ceil(f['on']*1.6))
  delta=plant[b,:2]-plant[a,:2]
  assert np.linalg.norm(delta-[f['dx'],f['dy']])<.009 and abs(np.linalg.norm(delta)-f['distance'])<.006
  assert m['feet'][b,f['leg'],2]==0 and r['f0']<=b<=r['f1']+1
for nm,wd,ht,num in [('main',1280,720,1920),('guide',1680,960,13440)]:
 p=K/(nm+'.mp4')
 if nm=='guide':assert p.stat().st_mtime>(K/'s60.jpg').stat().st_mtime
 cap=cv2.VideoCapture(str(p));assert cap.get(5)==48 and cap.get(3)==wd and cap.get(4)==ht and cap.get(7)==num
 cnt=0;diff=[];samples={}
 for r in R:
  if nm=='guide':
   start=r['sample']+(r['id']-1)*48*freeze
   for u in [1,96,191]:samples[start+u]=K/("s%d.jpg"%r['id'])
  else:samples[r['sample']]=K/'main'/('x%04d.jpg'%(r['sample']+1))
 while cap.grab():
  if cnt in samples or nm=='main' or cnt%48==0:
   ok,fr=cap.retrieve()
   assert ok
   y=cv2.resize(fr,(wd//4,ht//4),interpolation=cv2.INTER_AREA)
   assert y.std()>5 and y.max()>125
   if cnt in samples:
    d=cv2.absdiff(y,cv2.resize(cv2.imread(str(samples[cnt])),y.shape[:2][::-1],interpolation=cv2.INTER_AREA)).mean()
    diff.append(float(d));assert d<5,(cnt,d)
  cnt+=1
 cap.release();assert cnt==num and len(diff)==len(samples)
 stats[nm]=dict(frames=cnt,sha=sha(p),checks=len(samples),maxDiff=max(diff));print(nm,cnt,max(diff),flush=True)
stats['cue']=sha(K/'cue.json')
(K/'validated.json').write_text(json.dumps(stats,indent=1),'utf8')
