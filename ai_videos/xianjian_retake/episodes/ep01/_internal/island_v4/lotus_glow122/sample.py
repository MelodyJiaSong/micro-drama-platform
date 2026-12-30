from raster import *
probes=[2096,2140,2193,3150,3153,3156,3162,3175,3180,3193,3220,3276,3283,3304,3330,3333,3353,3384,3398,3454,3487,3505,3525,3557]
test=[cv2.resize(draw(f)[:,:960],(352,198),interpolation=cv2.INTER_AREA)for f in probes]
cv2.imwrite(str(H/'exam.jpg'),np.vstack([np.hstack(test[t:t+3])for t in range(0,len(test),3)]))
times=[]
for r in shots:
 hits=[]
 for q in r['samples']:
  f=q['fr'];vp=project(q['lens'])@look(np.array(q['eye']),np.array(q['target']))
  planes=np.concatenate([vp[3]+vp[:3],vp[3]-vp[:3]]);planes/=np.linalg.norm(planes[:,:3],axis=1)[:,None]
  if (np.min(planes@np.array([-9.6,66.22,.68,1]))>-.93 or 3138<=f<=3597 or (f>=3150 and np.min(planes@np.array([23,63,.38,1]))>-2)):
   hits.append(f)
 if hits:times.append([r['n'],hits[0],hits[-1]])
print('Visible',times,flush=True)
(H/'visibility.json').write_text(json.dumps(times))

