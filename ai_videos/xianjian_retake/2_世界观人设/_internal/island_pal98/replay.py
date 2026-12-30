from survey import *
import re
def story(ch,first,last,r):
 folder=source/f's020_s119/ch{ch}'
 script=(folder/'inputs.txt').read_text().splitlines()
 visits={j['i']:j for j in map(json.loads,(folder/'visits.jsonl').read_text('utf8').splitlines())}
 for j in range(first,last+1):
  dest=root/'game'/f'chapter{ch}'/str(r)/str(j)
  p=Play(folder/f'before{j}.rpg',dest)
  try:
   p.act('R\nG....',True)
   for cmd in script[script.index('K'+str(j))+1:script.index('K'+str(j+1))]:
    if cmd=='S2':continue
    if r==2 and re.fullmatch('G[0123]{6,}',cmd):
     for i in range(1,len(cmd),5):m,v=p.act('G'+cmd[i:i+5],True)
    else:m,v=p.act(cmd,True)
   expected=visits[j]
   result=p.log[-1]
   print(j,r,m,result['xy'],m==expected['s'] and list(result['xy'])==expected['xy'],flush=True)
  finally:p.close()
if __name__=='__main__':
 for r in (1,2):
  for ch,a,z in [(22,192,295),(23,375,393)]:story(ch,a,z,r)