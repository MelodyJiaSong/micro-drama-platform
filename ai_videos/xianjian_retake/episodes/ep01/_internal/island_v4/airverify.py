from airdraft import *
import cv2,re
def verify():
 q=rd(whole/'preview.json');m=rd(meet/'preview.json');b=rd(ash/'preview.json');s=rd(SB)
 a=rd(game/'_internal/evidence.json');pulse=[t for t,e in a['clips'][0]['sound'] if e==107]
 hits=rd(whole/'_internal/timeline.json')['hits']
 errs=[abs((h-hits[0])/24-(t-pulse[0])/1000) for h,t in zip(hits,pulse,strict=True)]
 assert len(hits)==7 and max(errs)<1/48+.00001
 board={(y['id'],x['id']):x for y in s['scenes'] for x in y['shots']};cnt=0;used=set()
 for r in [b,m]:
  for item in r['items']:
   v=board[item['chapter'],item['shot']]
   assert v['image']['path']==item['image'] and v['reviewOnly'] and abs(v['duration']-item['end']+item['t'])<.001,(item['title'],v['image'])
   used.add(item['image']);cnt+=1
 assert cnt==90
 expected={sha(fold('c34')/'赵灵儿正侧面选角第一轮/LY45.png'),sha(fold('c34')/'views/c34_赵灵儿_views.png')}
 assert sha(U/'views/c34_赵灵儿_views.png')in expected
 figs=0;n=0;ref=0
 for k in [32,33,38,39,40,41,42,43]:
  ps=sc(rd(PR),k)
  for area in ['groups','shots']:
   for z in ps[area]:
    folder=E/'scenes'/f's{k}'/area/z['id'].split('_')[-1]/'资料包'
    manifest=rd(folder/'manifest.json');n+=1;hs=set()
    for u in manifest['refs']:
     assert u['src']not in used and 'storyboard/'not in u['src'] and 'previews/' not in u['src'],u
     if u['kind']=='image'and u['key'].startswith('c34'):
      assert u['sha256']in expected and u['sha256']==sha(folder/u['file']) and (folder/u['upload']).is_file(),u
      hs.add(u['sha256']);ref+=1
    if hs:
     assert hs==expected,hs
     figs+=1
 print('storyboards, packs, LY45 packs, LY45 refs, maxThunderError',cnt,n,figs,ref,max(errs),flush=True)
 cap=cv2.VideoCapture(q['video']);records={};sample=[]
 for one,offset,stills in [(b,3905,[42,145,225,272,319,405,465,489,506,521,537,553,564,591,641,705,759,835,895]),(m,13110,[198,471,543,717,825,883,942,1014,1095,1175,1239,1282,1566,1732,1856,*[i-13110+1 for i in hits],2190,2354,2560,3212,3608,3718,3873,4003,4200,4334,4454])]:
  clip=cv2.VideoCapture(one['video'])
  for ix in stills:
   frames=[]
   for video,i in [(clip,ix),(cap,ix+offset)]:
    video.set(1,i);ok,frame=video.read();assert ok and np.std(frame)>2,(i,ok)
    frames.append(cv2.resize(frame,(256,144),interpolation=cv2.INTER_AREA))
   diff=float(cv2.absdiff(*frames).mean());assert diff<2.5,(ix,diff)
   records[ix+offset]=diff
   f=W/f'cut{ix+offset}.jpg';cv2.imwrite(str(f),frames[1]);sample.append(('%0.2f'%((ix+offset)/24),f))
  clip.release()
 cap.release()
 grid('breeze45/check_mix_1',sample[:19],4,245,138)
 grid('breeze45/check_mix_2',sample[19:],5,222,125)
 for entry in [q,b,m]:
  assert entry['sha256']==sha(entry['video']);dur(entry['video'],round(entry['duration']*24))
  assert all(abs(x['end']-y['t'])<1e-6 for x,y in zip(entry['items'],entry['items'][1:]))
  for u in entry['navigation']:
   assert (Path(u['href'].split('?path=')[-1])/'preview.json').exists(),u
 source=rd(A/'_internal/review_navigation.json')
 for loc in [ash,meet,whole]:
  assert any(x['path']==rel(loc) for x in source['scenePreviews'])
 for loc in [lit,game]:
  assert any(x['path']==rel(loc) for x in source['sourceReels'])
 wr(whole/'_internal/verified45.json',dict(video=q['sha256'],source=a['sha'],pulse_ms=pulse,frame_hits=hits,timing_error=errs,actor_hashes=sorted(expected),packs=n,charpacks=figs,review_only=cnt,match=records))
 print('sampled',len(records),'max diff',max(records.values()))
if __name__=='__main__':verify()

