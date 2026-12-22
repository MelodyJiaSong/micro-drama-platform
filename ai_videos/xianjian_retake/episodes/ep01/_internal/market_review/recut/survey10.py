from scan9 import *
from picture9 import probe
for group in [[0,1,2],[3,4],[7,10,13],[14,17]]:
 imgs={};pairs=[]
 for i in group:
  src=ed[i]['source'];st=next(z for z in probe(src)if z.get('width'));n=int(st['nb_frames']);print(i,n,st['width'],ed[i]['frames'],flush=True)
  ns=list(range(3,n,24 if i!=4 else 21))+[n-2];pic=take(src,ns)
  for k in sorted(pic):imgs[len(pairs)]=pic[k];pairs.append((len(pairs),str(i)+'   '+str(k)))
 sheet('src10_'+str(group[0]),imgs,pairs,6,218)
