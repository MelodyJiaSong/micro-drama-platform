from play50 import *
import play50
g=start.parent.parent/'ch23'
maps.clear()
maps['kitchen']=(start,['000000','000001','111111','1'],2,(100,59))
maps['posthall']=(g/'before419.rpg',[],4,(132,51))
maps['postloft']=(g/'before419.rpg',['0','11'],4,(121,49))
walkroute('pole_direct',['222','222','222','222','1','x','0','333'],[],g/'before361.rpg')
for i in (398,405,408,412,414,419):
 walkroute(f'event{i}',['1','33','1'],[],g/f'before{i}.rpg')
pathrun()
