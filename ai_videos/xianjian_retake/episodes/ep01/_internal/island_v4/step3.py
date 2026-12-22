from edit3 import *
from cuts import shotchanges
import time
for _ in range(112):
 for p in sorted(Q.glob('*/state.json')):
  if not p.with_name('cuts.json').exists():shotchanges(p)
 if len(list(Q.glob('*/cuts.json')))==31:break
 time.sleep(18)
o=timeline()
print('complete',len(o['entries']),len(o['lines']),len(o['markers']),o['frames']/24)
print('words',[(x['key'],x['text'],x['coverage'])for x in o['lines']if x['coverage']<.9])
wr(I/'rough.json',o)
