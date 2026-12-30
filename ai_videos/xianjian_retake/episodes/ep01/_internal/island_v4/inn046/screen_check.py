from verify_inn import *
import urllib.request
def caption_check():
 times=rd(C/'one.json')
 assert len(times)==87
 indices={round((a+b)*12):i for i,(a,b,t) in enumerate(times)}
 maxerr=0; pairs=[]
 for source in [V,F]:
  with av.open(str(source)) as video:
   v=video.streams.video[0];v.thread_type='AUTO'
   values={}
   for k,f in enumerate(video.decode(video=0)):
    if k in indices or any(a<=k<b for a,b in ranges):
     mat=np.frombuffer(f.planes[0],np.uint8).reshape(-1,f.planes[0].line_size)[630:690,60:1220]
     values[k]=mat.copy()
   pairs.append(values)
 for k,v in pairs[0].items():
  z=pairs[1][k]
  mask=(v>212)&(cv2.erode(v,np.ones((7,7),np.uint8))<60)
  if k in indices:assert mask.sum()>39,(k,mask.sum())
  if mask.any():
   err=float(np.mean(cv2.absdiff(v,z)[mask]))
   maxerr=max(maxerr,err)
   assert err<9,(k,err)
 print('captions',len(indices),'max delta',maxerr)
 save(W/'captions.json',dict(source=sha(V),output=sha(F),checked=len(indices),maxerr=maxerr))
def webcheck():
 host='http://127.0.0.1:8766'
 with urllib.request.urlopen(host+'/api/file?path='+rel(P)+'/preview.json')as u:q=json.loads(json.load(u)['content'])
 assert q==rd(P/'preview.json') and q['sha256']==sha(F)
 url=host+'/episode-preview?path='+rel(P)+'&v='+q['editVersion']
 assert urllib.request.urlopen(url).status==200
 with av.open(host+'/api/media?path='+q['video'])as v:
  st=v.streams.video[0]
  for k in [0,920,4566,4696,5000,5280,5373,6824,7045,8317]:
   v.seek(int(k/(24*st.time_base)),stream=st)
   frame=next(f for f in v.decode(video=0) if f.pts*st.time_base*24>=k)
   assert frame.pts*st.time_base*24==k
   print(k,next(r['shot']for r in q['items'] if r['t']<=k/24<r['end']))
 print(url)
if __name__=='__main__':
 if 'web' in sys.argv:webcheck()
 else:caption_check()
