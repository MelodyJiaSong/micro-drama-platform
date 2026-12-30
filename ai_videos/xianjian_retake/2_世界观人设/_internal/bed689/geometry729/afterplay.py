from play import *
for key,mark,uv in [('afterLoft',406,(123,45)),('afterHall',409,(131,52))]:
 maps[key]=(source.with_name(f'before{mark}.rpg'),[],4,uv)
 try:go(key)
 except Exception:traceback.print_exc()
for key,ch,moves in [('afterStairA',408,['0','111111111111111111111','000','3','3','3','000','000','000']),('afterStairB',412,['0','111111111111111111111','000','3','3','3','000','000','000']),('afterExit',419,['00000000','00000000','3333','000000','0'])]:
 run(key,moves,checkpoint=source.with_name(f'before{ch}.rpg'),maps=(4,5))

