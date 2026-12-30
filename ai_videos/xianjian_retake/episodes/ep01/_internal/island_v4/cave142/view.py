from src import *
reg=read(d/'_internal/reference_use.json')
for x in (d.parents[1]/'2_世界观人设/background/xianling/palace_v3/willow/views/island').glob('peach*.png'):
 print(x.name,reg['allowed'].get(sha(x)),sha(x) in reg['review'],sha(x)[:16])
 run('-i',x,'-vf','scale=360:-2',w/(x.stem+'.jpg'))
