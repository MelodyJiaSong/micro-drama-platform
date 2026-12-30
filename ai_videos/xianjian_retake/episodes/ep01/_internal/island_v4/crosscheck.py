from crossing import *
import hashlib
def inspect(i,f,n):
 streams=info(f)
 assert all(abs(float(x['duration'])-n/24)<.001 for x in streams[:2])
 assert int(streams[0]['nb_frames'])==n and streams[0]['avg_frame_rate']=='24/1'
 args=['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-threads','4','-i',str(f),'-an','-filter_threads','2','-vf','scale=112:64:flags=fast_bilinear,format=gray','-f','rawvideo','pipe:1']
 v=np.frombuffer(subprocess.check_output(args),dtype=np.uint8).reshape(-1,64,112)
 assert n==len(v)
 black=np.nonzero(v.max(axis=(1,2))<16)[0]
 freeze=[]
 for r in range(1,len(v),360):
  dif=np.abs(v[r:r+360].astype(np.int16)-v[r-1:min(r+359,len(v)-1)]).mean(axis=(1,2))
  freeze.extend((np.nonzero(dif<.16)[0]+r).tolist())
 runs=[]
 for pos in freeze:
  if runs and pos==runs[-1][-1]+1:runs[-1][-1]=pos
  else:runs.append([pos,pos])
 x=wav(str(f))
 assert abs(len(x)-n*B)<2050
 record=dict(sha=sha(f),streams=streams,frames=len(v),black=[int(x)for x in black if 13<x<n-22],holds=[r for r in runs if r[-1]-r[0]>18],samples=len(x),peak=round(20*math.log10(float(abs(x).max())),3))
 save(Q/f'check{i}.json',record)
 print('decoded',i,n,record['black'][:9],record['holds'][:10],record['peak'],flush=True)
def digest(p,args):
 z=subprocess.check_output(['ffmpeg','-v','error','-nostdin',*args,'-i',str(p),'-map','0:v','-c:v','copy','-f','hash','-']).decode().strip()
 return z
def audio_payload(p):
 args=['ffprobe','-v','error','-select_streams','a:0','-show_packets','-show_entries','packet=pts,data_hash','-show_data_hash','sha256','-of','json',str(p)]
 import json
 packets=json.loads(subprocess.check_output(args))['packets']
 return [(int(z['pts']),z['data_hash']) for z in packets]
def prove():
 t=digest(Q/'03.mp4',[])
 assert digest(m3,['-ss','149.625'])==t
 before=audio_payload(m3);after=audio_payload(Q/'03.mp4')
 shifted=[(ts-K*B,h)for ts,h in before[-len(after):]]
 assert shifted==after and -sr//8<after[0][0]<=0 and after[-1][0]+1024>=N3*B
 print('all AAC packets and sample positions match',len(after),after[0][0],after[-1][0],flush=True)
 save(Q/'landfall.json',dict(source=c['sha256'],offset=K/24,frames=N3,stream=t,identicalAudioPackets=len(after),firstPts=after[0][0],lastPts=after[-1][0],audioClock=sr))
if __name__=='__main__':
 with ThreadPoolExecutor(2)as ex:
  jobs=[ex.submit(inspect,*s)for s in [(2,Q/'02.mp4',N2),(3,Q/'03.mp4',N3),(1,m1,8319)]]
  for j in jobs:j.result()
 prove()

