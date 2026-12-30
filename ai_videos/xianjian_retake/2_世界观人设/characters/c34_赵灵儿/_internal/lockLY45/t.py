from role import *
t=card(read(cc))
print(str(t['sources'])[:720])
print('relations',[(g['label'],len(g['pictures']))for g in t['studies']['groups']])
for path in [old(3)/'audio_preview.json',old(7)/'audio_preview.json',ep/'audio_preview.json']:
 m=read(path)
 print(path.parent.name,[(x['file'])for x in m.get('downloads',[])][:6])
 print('names',collections.Counter(z['path'].split('c34_赵灵儿/')[1].rsplit('/',1)[0]for r in m['items'] for k in r.get('referencePacks',[])for z in k['images']if 'c34_'in z['path']))
print(sha(movie)==sha(prev/'c34_ZL75_turntable.mp4'))
