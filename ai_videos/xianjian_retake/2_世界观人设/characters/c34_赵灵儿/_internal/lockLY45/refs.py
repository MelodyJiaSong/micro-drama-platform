from boards import *
for n in (3,4,5,6,7,8,9,10):
 r=read(old(n)/'audio_preview.json')
 print('ep',n,'unaltered with refs',[(v['chapter'],v['shot'],len(v['frames'])) for v in r['items']if 'c34_' in str(v.get('referencePacks',[])) and 'lock75/'not in str(v['frames'])][:16])
 if n==3:
  for ix,v in enumerate(r['items'][97:109]):ff('-i',v['image'],'-vf','scale=222:126','-frames:v',1,w/'layout'/f'x{ix:02}.jpg')
ff('-i',w/'layout/x%02d.jpg','-vf','tile=4x3','-frames:v',1,w/'pond.jpg')
