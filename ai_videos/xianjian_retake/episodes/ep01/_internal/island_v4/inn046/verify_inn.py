from export_inn import *
import av
F=W/'review.mp4'
def run():
 pack=rd(W/'mix.json')
 assert sha(V)==pack['prior'] and sha(W/'mix.wav')==pack['master']
 q=rd(C/'next1.json')
 assert q['sha256']==sha(V)
 v=av.open(str(F))
 assert v.streams.video[0].frames==8319
 assert v.streams.audio[0].duration==16638000
 v.streams.video[0].thread_type='AUTO'
 photos={round(x['photoAt']*24):i for i,x in enumerate(q['items'])}
 assert len(photos)==115
 stills=W/'stills';stills.mkdir(exist_ok=True)
 checks={};opened=None
 black=[]
 for k,f in enumerate(v.decode(video=0)):
  assert f.pts*f.time_base*24==k and f.width==1280 and f.height==720
  if np.mean(np.frombuffer(f.planes[0],np.uint8)[::47])<21:black.append(k)
  if k in photos:
   z=f.to_ndarray(format='bgr24')
   assert cv2.imwrite(str(stills/f'still{photos.pop(k):03}.jpg'),cv2.resize(z,(640,360),interpolation=3),[cv2.IMWRITE_JPEG_QUALITY,91])
  if any(a<=k<b for a,b in ranges):
   if k in [a for a,b in ranges]:
    opened=cv2.VideoCapture(str(base));opened.set(1,k)
   ok,z=opened.read();assert ok
   expected=patch(z,k)
   got=f.to_ndarray(format='bgr24')
   checks[k]=round(float(cv2.absdiff(got[:602,900:],expected[:602,900:]).mean()),3)
   if k+1 in [b for a,b in ranges]:opened.release()
 assert k==8318 and not photos and len(checks)==234
 print('black',black,'worst',sorted(checks.items(),key=lambda a:-a[1])[:8],flush=True)
 assert set(black)<={3115} and max(checks.values())<4.5
 dry=read(I/'ferry/sync.wav');bed=read(I/'ferry/01beds.wav')
 decoded=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(F),'-vn','-f','f32le','-']),'f').reshape(-1,2)[:16638000]
 expected=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(W/'mix.wav'),'-af','alimiter=limit=0.733:level=false:attack=5:release=88:latency=1','-f','f32le','-']),'f').reshape(-1,2)
 voice={}
 for l in pack['voices']:
  sl=part(l['at']+.04,l['end']-.04)
  voice[l['line']]=round(corr(decoded[sl],expected[sl]),6)
 cue=read(I/'classic_inn/cue31.wav')
 sl=part(38.333333,38.82)
 sample=pack['sample'];assert sample==sl.start
 cc=corr(decoded[sl]-dry[sl.start-4480:sl.stop-4480],cue[1800000:1800000+sl.stop-sl.start])
 pre=corr(decoded[part(37.50,38.025)],dry[part(37.50,38.025)])
 print('cue',cc,'prior',pre,'voices',voice,flush=True)
 assert cc>.97 and pre>.965 and min(voice.values())>.99
 grid('result',[(F,[920,4566,4591,4646,4696,4900,5000,5190,5216,5294,5372,7045,7140,7620,7800,8112])],360,4)
 save(W/'verified.json',dict(sha=sha(F),frames=k+1,black=black,edits=checks,cue=cc,before=pre,voices=voice))
if __name__=='__main__':run()
