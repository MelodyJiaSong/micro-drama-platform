from cut15 import *
o=read(out/'edit.json');f=out/'all_raw.mp4'
times=sorted(set([p for c in o['clips'] if c['at']>=start for p in [c['at']-4,c['at']+3,c['at']+min(15,c['count']-1)]]+[x for x in [start+35,start+41,5187,5199,5206,5214,5228,5476,5554,5571,5658,5677]]))
pairs=[(k,'%.2f'% (k/24))for k in times];th=take(f,times)
for j in range(0,len(times),36):sheet('joins15_'+str(j),th,pairs[j:j+36],6,232)
