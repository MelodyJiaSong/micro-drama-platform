from play50 import *
g=start.parent.parent/'ch23'
maps.clear()
maps['kitchen']=(start,['000000','000001','111111','1'],2,(100,59))
maps['posthall']=(g/'before419.rpg',[],4,(132,51))
maps['postloft']=(g/'before419.rpg',['0','11'],4,(121,49))
for k,x in list(maps.items()):
 maps.clear(); maps[k]=x
 try:pathrun()
 except Exception as e:print(k,repr(e),flush=True)
for i in (419,414,412,408,405,398):
 try:walkroute(f'cue{i}',['3','11','3'],[],g/f'before{i}.rpg')
 except Exception as e:print(i,repr(e),flush=True)
