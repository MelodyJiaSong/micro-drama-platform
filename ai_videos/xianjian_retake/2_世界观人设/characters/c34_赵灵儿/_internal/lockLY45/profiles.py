from boards import *
ps=read(pp)['content']['scenes']
print('refs',next(r for s in ps for h in s.get('shots',[])for r in h.get('refs',[])if 'ZL75.png'in r.get('path','')))
d=read(ep/'_internal/reference_use.json')
for k,v in d.items():print(k,type(v).__name__,len(str(v)))
for h in [r for s in ps for r in s['groups'] if 'ZL75'in r['text']][:2]:
 a=h['text'];j=a.index('ZL75');print(a[max(j-55,0):j+110])
print(read(nav)['casting']['c34'])
print('zip',[t['file']for t in read(old(7)/'audio_preview.json')['downloads']])
print('new ref',str(read(p/'ep03_arc_v6/audio_preview.json')['items'][-1]['referencePacks'])[:450])
print('profiles',list(read(prev/'other.json')))
