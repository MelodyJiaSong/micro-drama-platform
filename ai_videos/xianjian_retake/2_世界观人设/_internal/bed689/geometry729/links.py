"""补跑大堂偏离的东端及战后上下楼、厨房与卧房接续、柴房机关。"""
from play import *
def repeat():
 for name,seed,seq in [
 ('hall3',baseline,['000000','000000','000000','0000','333','333','333','333','333']),
 ('afterStairC',source.with_name('before408.rpg'),['0','1111111111','111111111111','000','3','3','000','000','000']),
 ('afterStairD',source.with_name('before412.rpg'),['0','1111111111','111111111111','000','3','3','000','000','000']),
 ('lowerAdjacent',baseline,['0000000000','11111111','1111111111111','11','22222222222222','2']),
 ('annexAdjacent',baseline,['000','1111','111','22','333','2','3333']),
 ('storeTop',source,['222','222','222','222','1','x']),
 ('bedOuter',baseline,['0','11','222','3333333333333333333333','222','222']),
 ('hallEast4',baseline,[x['seq'].split('G',1)[1].rstrip('.') for x in j(GAME/'hall2/walk.json')[1:7]])]:
  if not (GAME/name/'walk.json').exists():
   run(name,seq,checkpoint=seed,maps=(2,3,4,5))
if __name__=='__main__':repeat()

