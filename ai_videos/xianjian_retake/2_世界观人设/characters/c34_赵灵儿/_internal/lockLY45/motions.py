from role import *
for k in ('ep03_island_cut','ep03_arc_v2','ep04_arc_v2','ep05_arc_v2','ep06_arc_v2'):
 f=p/k/'preview.json'
 if f.is_file():
  v=read(f);print(k,str(v.get('video'))[-52:],v.get('duration'),len(v['items']),str(v['items'][-1])[:190], v.get('tagline','')[:50])
for i,r in enumerate(read(old(3)/'audio_preview.json')['items']):
 if r['chapter']in ['s38','s39']:print(i,r['chapter'],r['shot'],[Path(v['image']).name for v in r['frames']])
print([q['path'].split('/')[-1]for q in read(nav)['sceneCuts']])
print('ref',str(read(ep/'audio_preview.json')['links'])[:220])
