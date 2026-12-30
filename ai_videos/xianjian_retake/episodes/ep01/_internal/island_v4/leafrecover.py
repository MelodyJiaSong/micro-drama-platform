"""Retrieve only the approved take. Stop if a new cut wins the review slot."""
from leafcut import *
from leafstatus import check_take,words
import re,time,sys,subprocess
live='730ef9aee008ddb396a0fb6842e9f0011733a8df3504f81b334a644362c87058'
def current():
 snapshot=rd(tpath/'preview.json')
 return snapshot['sha256']==live and snapshot==rd(L/'published.json') and [p['text'] for p in rd(L/'script.json')['thoughts']]==utterances
def align(ws,dur):
 w=[(c,float(x['start']),float(x['end'])) for x in ws for c in re.findall(r'[\u4e00-\u9fffA-Za-z0-9]',x['text'])]
 targets=[''.join(re.findall('[\u4e00-\u9fff]',t))for t in phrases]
 assert ''.join(t[0] for t in w)==''.join(targets),'unexpected transcript'
 assert all(0<=s<e<=dur+.04 for c,s,e in w)
 starts=[];idx=0
 for t in targets:
  starts.append((w[idx][1],w[idx+len(t)-1][2]));idx+=len(t)
 arr=[]
 for ix,(a,b) in enumerate(starts):
  prv=0 if not ix else starts[ix-1][1]
  nxt=dur if ix==len(starts)-1 else starts[ix+1][0]
  assert a>=prv and b<=nxt and .51<(b-a)/(vt[ix][1]-vt[ix][0])<1.15
  arr.append((max(a-.089,(a+prv)/2),min(b+.145,(b+nxt)/2)))
 return arr
def test():
 fake=[]
 for t,(a,b)in zip(phrases,vt):fake.append(dict(text=t,start=a,end=b))
 assert len(align(fake,43))==4
 for bad in [fake[1:],fake[::-1],fake+[fake[-1]]]:
  try:align(bad,43)
  except AssertionError:continue
  raise ValueError('permitted stale words')
def apply():
 assert current()
 take=rd(dest/'take.json');path=R/take['src'];assert sha(path)==take['sha']
 spans=align(words(),len(wav(str(path)))/sr)
 assert current()
 save(DUB/'aligned.json',[dict(text=t,label='心声',path=take['src'],sha=take['sha'],start=a,stop=b)for t,(a,b)in zip(phrases,spans)])
 for task in ('leafmix','leafrelease'):
  subprocess.run([sys.executable,'-u',str(I/(task+'.py'))],check=True,timeout=240)
 checks=rd(L/'qc.json')
 assert current()and checks['received']and len(checks['heardLevels'])==4 and checks['sha']==sha(L/'draft.mp4')
 subprocess.run([sys.executable,'-u',str(I/'leafrelease.py'),'show'],check=True,timeout=180)
 subprocess.run([sys.executable,'-u',str(I/'leafweb.py')],check=True,timeout=180)
 print('published',checks['sha'],flush=True)
if __name__=='__main__':
 test();assert current();print('active subtitle version verified',flush=True)
 if 'watch' in sys.argv:
  stop=time.monotonic()+1200
  for k in range(6):
   if not current() or time.monotonic()>stop:break
   if check_take():
    apply();break
   if k<5:time.sleep(min(224,max(0,stop-time.monotonic())))
