from scout import *
import cv2,numpy as np
p=E/'previews/ep03_island_full';z=rd(p/'preview.json');v=R/z['video'];q=rd(p/'_internal/timeline.json')
assert sha(v)==z['sha256'];print('fingerprint',sha(v),flush=True)
shots=z['items'];assert len(shots)==len(q['shots'])
pairs=[];v0=cv2.VideoCapture(str(v));v0.set(cv2.CAP_PROP_N_THREADS,3)
points=[1.,3.64,21.62,53.,128.2,152.,168.1,177.61,186.,188.19,188.67,189.3,201.,210.4,276.5,307.56,349.,392.3,414.,430.6,440.8,457.,503.,525.7,528.28,529.14,530.,549.,566.,596.5,600.9,665.,681.,698.3]
for t in points:
 v0.set(1,round(t*24));success,f=v0.read();assert success and np.std(f)>3,t
 dst=I/'assembly'/('verify_%06d.jpg'%round(t*24))
 cv2.imencode('.jpg',cv2.resize(f,(375,211),interpolation=cv2.INTER_AREA))[1].tofile(str(dst))
 pairs.append((str(t),dst))
v0.release()
grid('joinedcheck',pairs,5,209,118)
for f,h in q['assembly']['sources'].items():assert sha(f)==h
for f,h in q['source_edits'].items():assert sha(f)==h
assert all((R/x['image']).exists()and 0<=x['t']<x['end']for x in shots)
assert all(x['end']==y['t']for x,y in zip(shots,shots[1:]))
wr(p/'_internal/spotcheck.json',dict(review=z['sha256'],sampled=points,chapters=z['chapters'],shots=len(shots),frames=q['frames']))
print('ok',len(points))
