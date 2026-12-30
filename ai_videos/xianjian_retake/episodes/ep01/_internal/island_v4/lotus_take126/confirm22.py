from units import *
from tools.scene_review import active
import urllib.request,re
z=W/sys.argv[1];rr=read(z/'review.json');u=Path(rr['path']);meta=read(u/'preview.json')
assert sha(meta['video'])==rr['sha']==read(z/'cut.json')['sha']==read(z/'screen.json')['version']
assert len(meta['items'])==22 and all(a['end']==b['t']for a,b in zip(meta['items'],meta['items'][1:]))
assert [x['key']for x in meta['items']]==[x['key']for x in doc['items'][:22]]
assert read(z/'screen.json')['errors']==[] and abs(read(z/'screen.json')['played'][0]-meta['duration'])<.02
assert read(z/'hear.asr.json')['source_sha256']==sha(z/'hear.wav')
assert read(z/'independent.json')['source']==rr['sha']
nav=[s for s in read(D/'2_世界观人设/_internal/review_navigation.json')['sceneCuts']if s['path']==rr['path']]
assert len(nav)==1 and '22'in nav[0]['title']
st=status();assert st['accepted']==16 and st['states']=={'downloaded':16} and st['creditsInReceipts']==1280
new=read(W/'remaining/review-link.json');token=new['url'].split('/')[-1]
rec=vr.load(token)
assert vr.fingerprint(rec)==new['digest']and rec['plan']==dict(q,rows=rows[16:])
assert vr.current(token,rec['plan'])and active(token,rec)
assert st['byid'].keys().isdisjoint(read(W/'remaining/scope.json')['groups'])
assert all(sha(W/k/'original.mp4')==read(W/k/'video.json')['sha']for k in st['byid'])
assert all(sha(x['path'])==x['digest']for x in read(z/'cut.json')['slots'])
assert not (vr.QUEUE/token/'clicked.json').exists()
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(new['url'],timeout=110)as r:
 content=r.read().decode('utf8')
 assert r.status==200 and all(x in content for x in read(W/'remaining/scope.json')['groups'])
 print([re.sub(r'<[^>]+>',' ',s) for s in re.findall('.{0,22}积分.{0,28}',content)[:2]])
write(z/'handoff.json',dict(at=utc(),review=rr,submitted=st,queue=new,remoteASR=read(z/'hear.asr.json')['actual_transcription']['text'],nav=nav[0],locked=False))
print(rr['url'],rr['count'],len(rr['new']),len(rr['old']),new['groups'],new['seconds'],new['url'])
