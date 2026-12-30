from role import *
for k in ('ep03_island_cut','ep03_island_full','ep03_motion_v1','ep03_rescue_v2','ep03_spring_game','ep04_lotus_cinema','first_meeting_zl75'):
 f=p/k/'preview.json'
 if not f.exists():continue
 m=read(f);print(k,round(m['duration']),[(v['id'],v['title'][:12])for v in m['chapters'][-5:]],len(m['items']))
for f in [ep/'audio_preview.json',p/'abyss_photo_review/audio_preview.json']:
 m=read(f)
 print(f.parent.name, [r.get('label')for r in m.get('navigation',[])][:10],list(m.keys()))
print('ref trans counts',[(u['chapter'],u['shot'],[a.get('path','').split('/')[-1]for k in u.get('referencePacks',[])for a in k['images'] if 'c34_'in a.get('path','')])for u in read(old(3)/'audio_preview.json')['items'] if 'c34_' in str(u) ][:6])
