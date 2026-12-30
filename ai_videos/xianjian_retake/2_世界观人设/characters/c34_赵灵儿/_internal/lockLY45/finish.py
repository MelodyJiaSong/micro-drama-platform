from shelf import *
import requests
docs=[sb,cc,nav,pp]
for f in docs:
 data=read(f)
 for x in ['ZL75.png','lock75/frames/','_arc_v6','ZL60.png']:
  assert x not in str(data),(f,x)
for f in read(w/'other.json'):
 m=read(f);prior=read(w/'before'/Path(f).resolve().relative_to(show))
 if 'abyss_photo_review' in f:
  assert len(m['items'])==424 and 'ep03_spring_ly45/'in str(m)
  print('Parallel long-form assembly',m['audio'],len(m['cues']))
 else:assert prior['cues']==m['cues'] and prior['audio']==m['audio']
 assert Path(m['audio']).is_file()
 assert all(Path(fr['image']).is_file() for i in m['items']for fr in i['frames'])
 assert 'lock75/frames/'not in str(m)
assert len(set(sha(get(k))for k in chosen))==117
review=read(ep/'_internal/reference_use.json')['review']
assert all(sha(get(k))in review for k in chosen)
for sc in scene_board.scenes(ep):
 if 38<=int(sc['id'][1:])<=47:assert not scene_board.stale(ep,sc),sc['id']
for rec in read(w/'plan-index.json').values():assert sha(rec['frame'])==rec['sha256']
for doc in card(read(cc))['shots']:
 assert Path(doc['image']).exists()
 assert read(nav)['frameThumbs'][doc['scene']+'/'+doc['shot']]['path']==doc['image']
print('9 secondary manifests; 117 unique frames; 73 planning frames;',len(card(read(cc))['shots']),'linked card shots')
for name in ('ep03_spring_ly45','first_meeting_ly45'):
 r=read(w/f'browse_{name}.json');assert not r['errors']
 for fold,obs in r['checked'].items():
  q=read(p/fold/'preview.json')
  assert q['video']in obs[2] and sha(q['video'])==q['sha256']
  assert all(Path(it['image']).exists()for it in q['items'])
  print(fold,len(q['items']),q['duration'])
for k in (direct,direct+'episodes.html',direct+'LY45-boards.zip',direct+'LY45.zip',host+link(3),host+link(4),home):
 with requests.get(k,stream=True,timeout=15)as r:assert r.status_code==200,(k,r.status_code)
print('all public links OK')
f=read(p/'first_meeting_ly45/preview.json')
for i,x in enumerate((8,32,37,41,49,54,58,59)):
 h=f['items'][x]
 ff('-ss',(h['t']+h['end'])/2,'-i',f['video'],'-frames:v',1,'-vf','scale=322:182',w/'layout'/f'film{i:02}.png')
ff('-i',w/'layout/film%02d.png','-vf','tile=2x4','-frames:v',1,w/'film.jpg')
