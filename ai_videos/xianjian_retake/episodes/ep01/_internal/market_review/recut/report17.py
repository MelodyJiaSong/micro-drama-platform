from touch17 import *
f=out/'all.mp4'
o=read(out/'edit.json')
rec=read(out/'verified_all.json')
check(o);assert sha(f)==rec['sha']==read(out/'listening.json')['episode']==read(out/'screen.json')['sha']
assert o['cues']==prev['cues'] and len(o['items'])==57
bo=read(out/'boundaries.json');assert rec['sha']==bo['movie']and bo['dark']==bo['silence']==[]
assert set(bo['single_frames'])<=set(read(base16/'boundaries.json')['single_frames'])
pts=[(s,s+e)for s,e in bo['holds']]
q=take(f,sorted(set(i for pair in pts for i in pair)))
mov=[(s,t,round(float(cv2.absdiff(q[s],q[t]).mean()),2))for s,t in pts];assert all(d>.35 for s,t,d in mov)
p=json.loads((pg/'ep02_river_soft/preview.json').read_text('utf8'))
assert p['sha256']==rec['sha']==sha(p['video'])
assert all(Path(z['image']).exists()for z in p['items'])
assert p['video'] in read(out/'browser15.json')['checked']['ep02_river_soft'][2]
assert not read(out/'browser15.json')['errors']
assert all(Path(k['src']).exists() and sha(k['src'])==k['sha']for k in read(out/'picture.json')['cuts'])
def source(v,frame):
 z=next(z for z in v if z['at']<=frame<z['at']+z['count'])
 return (z['key'],z['frames'][0]+frame-z['at'],z['fx'])
assert o['cues']==cut16['cues']and o['clips']==cut16['clips']
assert read(out/'listening.json')['identical_stream']==rec['streams']['a:0']
for j,at,pre,tail,style,key,note in ramps:
 assert abs(next(it['t'] for it in p['items']if it['shot']==key)*24-at+pre)<.0001
ix=sorted(set(k for j,at,pre,tail,style,key,note in ramps for k in range(at-pre-3,at+tail+4)))
q=take(f,ix);g={i:cv2.resize(x,(112,63),interpolation=cv2.INTER_AREA)for i,x in q.items()}
ms=[]
for j,at,pre,tail,style,key,note in ramps:
 delta=[round(float(cv2.absdiff(g[k],g[k-1]).mean()),2)for k in range(at-pre-1,at+tail+3)]
 print(style,delta);assert max(delta)<21
 ms.append(dict(at=at,style=style,change=delta))
save(out/'transition_review.json',dict(sha=sha(f),previous=sha(master16),slow=mov,cues=len(o['cues']),dissolves=ms,streams=rec['streams'],browser=sha(out/'browser15.json'),source_asr=sha(out/'listening.json'),viewer=sha(out/'screen.json')))
print('checked',len(o['cues']),rec['sha'])
