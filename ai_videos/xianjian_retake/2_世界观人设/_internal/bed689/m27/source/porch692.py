"""PAL98, from the night-of-arrival save. Check every floor tile on the inn apron
and capture the actual transition into the hall. Keep the wider village survey separate."""
import sys
from pathlib import Path
from scout690 import *
data=json.loads((w/'game/walkable_inn.json').read_bytes())
ckpt=w.parents[2]/data['checkpoint']
assert hashlib.sha256(ckpt.read_bytes()).hexdigest()==data['sha']
if __name__=='__main__':
 for tag,acts in [('awning692',['2','2','2','111','11','0000','3333','333','00','0']), ('wellToInn692',['00','0000','000','333','000','222','111','2222','222','22','2','2']),('porchWest692',['11','11','111','111','00','00','333','333','3333','22','22','2'])]:
  run(tag,acts,checkpoint=ckpt,maps=(5,4))
 def apron(dest):
  return 85<=dest[0]<=105 and 16<=dest[1]<=24 or dest[1]==15 and 93<=dest[0]<=97
 sweep('apron',ckpt,[],5,(95,17),within=apron)
