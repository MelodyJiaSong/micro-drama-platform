from base import *
rs=read(w/'beds.json');dock=rs['s30'][0]
for r in rs['s30']:
 r.update(source=dock['source'],place='渔翁的石堤',anchors=['石堤','岸线'],dist=6.2,lens=35.5+r['num']*.45,eye=.83)
 for i,a in enumerate(r['actors']):
  a['x']=round(r['cx']+((530 if i else 275)-640)*(r['dist']+a['y'])*36/1280/r['lens'],3)
save(w/'beds.json',rs)
p=w/'revise3.py';s=p.read_text('utf8').replace("  origin=old[0]['sources'][0]","  origin=ref(paths[row['source']])");p.write_text(s,'utf8')
p=w/'layout_v3.py';s=p.read_text('utf8').replace('for k,rows in plans.items():',"for k,rows in plans.items():\n if k!='s30':continue");(w/'dock_layout.py').write_text(s,'utf8')

