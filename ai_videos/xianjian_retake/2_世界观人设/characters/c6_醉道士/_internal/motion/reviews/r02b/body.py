from pathlib import Path
import numpy as np
import json
r=Path(__file__).resolve().parent;m=r.parents[1];c=m.parents[1]
for k in ['a611','a615','a616','a619','a621','a622','a624']:
 a=np.genfromtxt(m/'takes'/'v006'/k/'pose.csv',delimiter=',',names=True)
 v=lambda p:np.column_stack([a[p+i] for i in 'XYZ'])
 def min_gap(a,b,c,d):
  h=np.linspace(0.,1.,101)[None,:,None];p=a[:,None,:]+(b-a)[:,None,:]*h
  v=d-c
  l=np.clip(np.sum((p-c[:,None,:])*v[:,None,:],axis=2)/np.sum(v*v,axis=1)[:,None],0,1)
  dif=np.linalg.norm(p-c[:,None,:]-l[:,:,None]*v[:,None,:],axis=2)
  return dif.min(axis=1)
 span=v('rHip')-v('lHip');feet=v('rFoot')-v('lFoot')
 lateral=np.sum(span*feet,axis=1)/np.linalg.norm(span,axis=1)
 print(k,'lateral',float(lateral.min()),'legs')
 arr=[]
 for i,j in [('Hip','Knee'),('Knee','Foot')]:
  s=min_gap(v('r'+i),v('r'+j),v('l'+i),v('l'+j))
  arr.append(s)
  print(i+j,'min',round(s.min(),4),int(s.argmin()),'under 7 cm',int(np.sum(s<.07)))
 if k=='a624':
  for i in [0,31,46,49,55,60,65,71,76,81,86,92,98,112,126,164]:print(i,'rHip,lHip,rKnee,lKnee,rFoot,lFoot',*(list(v(x)[i].round(3)) for x in ['rHip','lHip','rKnee','lKnee','rFoot','lFoot']),'gaps',round(arr[0][i],3),round(arr[1][i],3))
 q=json.loads((r/(k+'.json')).read_text())
 print('bone ranges',[(k,round(v[0],3),round(v[2],3)) for k,v in q['bones'].items() if abs(v[2]-v[0])>.0005])
