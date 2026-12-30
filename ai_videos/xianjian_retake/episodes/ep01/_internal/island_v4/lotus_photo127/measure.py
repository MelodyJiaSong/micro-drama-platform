from base import *
sys.path.insert(0,str(H))
import raster as r
import numpy as np
roots=np.arange(len(r.names))
for _ in range(22):roots=np.where(r.parent[roots]>=0,r.parent[roots],roots)
result={}
for j in [3,33,34,36,50,51,72,77,79]:
 row=read(P/'_internal/calibration.json')['shots'][j-1]
 fr=row['view']['fr'];r.move(fr);r.volumes(r.dynamic)
 pt=np.array(row['view']['p'])
 area=[]
 for i in np.where(r.film)[0]:
  root=r.names[roots[i]];n=r.names[i]
  if not n.startswith(('叶面','莲池','顶面','折堤','石台','林道','堤身','入阵','青石','堤沿','台面','石堤','落脚','石匾基','洞天匾')):continue
  if root.startswith('白柱') and root!='白柱00':continue
  c=r.centers[i,:3];xy=np.linalg.norm(c[:2]-pt[:2])
  if xy>7 and not (n.startswith(('莲池','折堤','林道','青石','堤身','石堤'))or root.startswith('白柱')):continue
  loc=np.linalg.inv(r.ms[i])@np.append(pt,1)
  surface=round(float(c[2]+sum(abs(r.ms[i,2,:3]))*(.12 if n.startswith('叶面')else .5)),3)
  area.append((round(float(xy),3),root,n,surface,round(float(np.linalg.norm(loc[:2])),3)))
 result[j]=dict(frame=fr,location=pt.tolist(),checks=sorted(area))
 print(j,sorted(area)[:4])
dump(F/'measure.json',result)

