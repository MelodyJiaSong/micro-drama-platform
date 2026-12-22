from edit3 import *
import score3
elt=timeline(True)
score3.T=I/'test/mix';score3.T.mkdir(exist_ok=True)
score3.stems=score3.T/'stems';score3.stems.mkdir(exist_ok=True)
catalog=rd(D/'_internal/music/catalog.json')
for k in [12,37,65,70,77,87]:
 for ver in ['A','B']:
  p=D/'_internal/music/arrangements'/('%03d'%k)/ver
  assert rd(p/'request.json')['request_id']==rd(p/'receipt.json')['request_id']
  assert rd(p/'receipt.json')['track']==k
  print(k,ver,round(sf.info(str(p/'music.wav')).duration,1),flush=True)
print('catalog ok')
real=score3.make
text=(I/'score3.py').read_text('utf8');test=text[text.index('def make('):text.index(' # Use the game')]
test+="""
 lay(87,'game',0,13,-30,.8,1)
 lay(37,'B',12.55,44,-26,.63,1.6)
 lay(12,'A',43,o['frames']/24,-28,1.3,1.4)
"""
test+=text[text.index(' # Gentle dialogue'):text.index("if __name__")]
exec(test,score3.__dict__)
parts=elt['entries'][:5]
sel=[x for x in parts if x['key']!='ep1_s23_g1'];sel[0]=dict(sel[0],overlap=0)
score3.make(dict(entries=sel,frames=sel[-1]['end'],lines=elt['lines']))
