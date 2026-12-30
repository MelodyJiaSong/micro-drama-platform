from raster import *
probes=[2894,2910,2915,2918,2923,2926,2930,2934,2939,2944,2949,2955]
test=[cv2.resize(draw(f)[:,:960],(384,216),interpolation=cv2.INTER_AREA)for f in probes]
cv2.imwrite(str(H/'open.jpg'),np.vstack([np.hstack(test[t:t+3])for t in range(0,len(test),3)]))
times=[]
for r in shots:
 hits=[]
 for q in r['samples']:
  vp=project(q['lens'])@look(np.array(q['eye']),np.array(q['target']))
  planes=np.concatenate([vp[3]+vp[:3],vp[3]-vp[:3]]);planes/=np.linalg.norm(planes[:,:3],axis=1)[:,None]
  if np.min(planes@np.array([18.38,49.19,.05,1]))>-1.94:hits.append(q['fr'])
 if hits:times.append([r['n'],hits[0],hits[-1]])
print('Visible',times,flush=True)
(H/'visibility.json').write_text(json.dumps(times))
