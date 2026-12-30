from boards import *
spring=p/'first_meeting_zl75';master=p/'ep03_island_full';i4=ep/'_internal/island_v4'
def inventory():
 data=read(spring/'preview.json');m=read(master/'preview.json')
 print([(d['duration'],d['video'],len(d['items']),[(s['width'],s['height'],s['r_frame_rate'])for s in probe(d['video'])if s['codec_type']=='video'])for d in (data,m)])
 print([(i,a['title'][:22],round(a['t'],1),Path(a['image']).name)for i,a in enumerate(data['items'])if i<29])
 print('filesame',sum(a.get('image')==b.get('image')for a,b in zip(data['items'],m['items'][-60:])))
 (w/'special').mkdir(exist_ok=True)
 for idx,r in enumerate(data['items']):
  ff('-i',r['image'],'-vf','scale=196:110,setsar=1','-frames:v',1,w/'special'/f'{idx:02}.jpg')
 ff('-i',w/'special/%02d.jpg','-vf','tile=6x10:padding=3','-frames:v',1,'-q:v',2,w/'special.jpg')
if __name__=='__main__':inventory()
