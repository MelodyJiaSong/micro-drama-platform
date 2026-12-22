from select15 import *
o=base()
draw(o,0,[(4,35,crop(672,596,32)),(35,264)],[(1,4,19,65),(2,68,100,254)])
ff('-i',part(o['clips'][-2]),'-ss',.75,'-frames:v',1,rd/'open15.jpg')
print(o['audio'][-1])
for i in range(5):
 if (raw/f'{i}.json').exists(): print(i,read(raw/f'{i}.json')['marks'][:20])

