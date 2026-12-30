from spring import *
print('grid',[(i,r['shot'],round(r['t']*24),round(r['end']*24),r.get('subtitle',''))for i,r in enumerate(first['items'])if i in sum(blocks,[])])
print('offsets',set(round(b['t']*24)-round(a['t']*24)for a,b in zip(first['items'],whole['items'][-60:])))
print('subs', [(f.name,f.stat().st_size) for f in (spring/'_internal').glob('*.ass')])
print('meta',str(first['notes'])[:390],first['version'])
print('diff',[(k,s.get('subtitle'),t.get('subtitle')) for k,(s,t)in enumerate(zip(first['items'],whole['items'][-60:])) if t.get('subtitle')!=s.get('subtitle')][:4])
print(str(first['navigation'])[:350]);print(str(read(nav)['scenePreviews'][49])[:230])
