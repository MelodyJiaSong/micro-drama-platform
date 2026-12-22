from route10 import *
o=read(out/'edit.json');pairs=[]
for ix,z in enumerate(o['clips']):
 k=z['at'];n=z['count']
 for frame in ([k+2,k+n//2,k+n-3]if z['ix']!=-1 else [k+n//2]):
  pairs.append((frame,str(ix)+' '+str(round(frame/24,2))+' '+z['key'].replace('ep1_','')))
for j in range(0,len(pairs),45):
 a=pairs[j:j+45];imgs=take(out/'all_raw.mp4',[t for t,_ in a])
 sheet('recheck10_'+str(j),imgs,a,5,215)
