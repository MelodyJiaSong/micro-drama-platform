from film3 import *
from score3 import wav,db
o=timeline(True)
print(len(o['lines']),len(o['entries']),flush=True)
def sample():
 check=[(m['key'],m['start'],m['end'])for m in o['entries']]
 frameset=[f for f in o['entries']if f['key']in ('ep1_s27_g2','ep1_s39_g1','ep1_s40_g1','ep1_s40_g2','ep1_s41_g1')]
 parts=[];temp=[];count=0
 for i,m in enumerate(frameset):
  k=m['key'];start=count-m['overlap'];shift=start-m['start']
  count=m['end']+shift;parts.append(dict(**{k:v for k,v in m.items()if k not in ('start','end')},start=start,end=count))
  for l in o['lines']:
   if l['key']==k:temp.append({**l,'a':l['a']+shift/24,'b':l['b']+shift/24})
 return dict(entries=parts,lines=temp,markers=[],frames=count)
import film3,edit3
film3.T=edit3.T=I/'test';film3.T.mkdir(exist_ok=True)
p=sample();wr(film3.T/'sample.json',p);encode(p)
print('test',p['frames'],flush=True)
