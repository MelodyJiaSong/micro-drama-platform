from act import *
from axisplan import viewer
import asr3
asr3.work=G
assert sha(res)==rd(G/'checkact.json')['sha']
a=asr3.voicecheck('master',res)
if a:
 for i,(x,y) in enumerate([(206,224),(264,275),(318,344)]):
  print(''.join(w['text'] for w in a['words'] if x<=w['start']<y))

