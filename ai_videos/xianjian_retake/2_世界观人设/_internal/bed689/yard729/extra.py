from replay import *
run('opposite',['00000','00000','00000','000','000','333','333','222','3333','000','1111','1111'])
run('neighbour',['33333','33333','00000','00000','00000','00000','00000','11111','11111','00000'])
run('wall',['00000','00000','11111','11','33','1','2','333333','00000','00000','11111','11111','11111'],(5,10))
run('rim2',['00000','00000','0000','333','2','1','1','22','1','0','33','00','2','11'])
d=root.parent
s=json.loads((d.parents[2]/'_internal/environment_surveys.json').read_text('utf8'))
print('surveys',[(k,list(v.keys())) for k,v in s.items() if k.startswith('yuhang/') and 'inn' in k])
q=json.loads((d.parents[2]/'_internal/environment_spaces.json').read_text('utf8')); print('nodes type',type(q['nodes']),str(q['nodes'])[:220])
r=json.loads((d.parents[2]/'_internal/asset_registry.json').read_text('utf8'));print('registry',type(r['environments']),str(r['environments'])[:240])
print('files',list((d/'m38/inspection/house_yuhang').glob('*inn*'))[:3])
