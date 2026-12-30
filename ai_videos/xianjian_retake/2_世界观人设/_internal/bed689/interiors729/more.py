from evidence import *
from scout690 import baseline
from walk import run
for k,path in {
 'north':['2','22','00','00','333333333','2','2','22','00','00'],
 'sick':['2','0','0','33333','3333','2','0'],
 'stair':['0','11','3','1','3','222','222','000','111111','222'],
 'lowerend':['0000000000','11111111','11111111111111','2','1','2','0','3','00','22222','3333','222'],
 'cookreturn':['0000000000','11111111','3','3','1','1','111111111','2222','0000','3333333333']
}.items():
 run(k,path,checkpoint=baseline,maps=(2,3,4))
 f=o/'game'/k/'walk.json'
 grid(k+'_game',[(i['frame']+' m'+str(i['map'])+' '+str((i['u'],i['v'])),f.parent/i['frame'])for i in load(f)],320,200,4)
