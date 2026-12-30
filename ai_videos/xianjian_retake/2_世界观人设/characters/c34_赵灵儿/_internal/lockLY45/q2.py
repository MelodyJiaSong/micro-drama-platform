from role import *
for s in read(sb)['scenes'][37:40]:
 print(s['id'],[(x['id'],Path((x.get('image')or{}).get('path','')).name,len(x.get('inserts',[])))for x in s['shots']])
for i in range(1,11):
 q=read(old(i)/'audio_preview.json')
 print(i,len(q['items']),sum(len(it['frames'])for it in q['items']),set(j for j,g in enumerate(groups)if set(g)&{u[-1]for u in read(prev/f'uses{i}.json')}))
print([(f.name,sha(f)[:8])for f in li.glob('views/*.png')])
print('n',read(nav)['scenePreviews'][51])
