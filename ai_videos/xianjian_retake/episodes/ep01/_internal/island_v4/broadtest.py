from broadtimeline import *
from broadproof import poseproof
import crosscheck,shutil
def inspect():
 f=O/'draft.mp4';crosscheck.Q=O
 crosscheck.inspect('wide',f,2088)
 poseproof()
 r=rd(O/'proof.json')
 assert r['start_gap']>4 and r['cut2']<.18
 v=wav(str(f));a=wav(str(O/'dialogue.wav'));e=wav(str(O/'beds.wav'));test=[]
 for j,(l,u,tx)in enumerate(wordline[2:]):
  d=portion(a,l,u).ravel().astype(float);s=portion(v,l,u).ravel().astype(float);c=portion(e,l,u).ravel().astype(float)
  db=round(float(20*np.log10(np.linalg.norm(d)/np.linalg.norm(c))),2)
  corr=round(float(np.dot(d,s)/np.linalg.norm(d)/np.linalg.norm(s)),4)
  print(l,tx,db,corr,flush=True)
  test.append(dict(line=tx,start=l,end=u,aboveBed=db,measuredCorr=corr))
 assert all(x['aboveBed']>6 and x['measuredCorr']>.84 for x in test) and len(test)>=6
 assert np.max(abs(portion(a,62,75)))==0
 assert sha(O/'mix.wav')==rd(O/'mix.json')['master'] and len(rd(O/'mix.json')['events'])==21
 save(O/'heard.json',dict(sha=sha(f),spoken=test))
def refs():
 refs=O/'seedance';refs.mkdir(exist_ok=True)
 out=[]
 for n in [32,33]:
  mov=O/f'ref{n}.mp4'
  streams=__import__('json').loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(mov)]))['streams']
  assert len(streams)==1 and streams[0]['codec_type']=='video' and int(streams[0]['nb_frames'])==720 and float(streams[0]['duration'])==30
  folder=O/f'tide{n}';g=(folder/'gl.py').read_text('utf8')
  assert 'poses[cue]=0'in g and all(k not in g for k in ['cycle','spiral','vortex'])
  assert not any(z in ' '.join(rd(folder/'keys.json')).lower()for z in ['vortex','cyclone','tornado','whorl','dustring','spellfx','gustfx'])
  if n==32:
   assert sha(mov)!=sha(O/'motion32.mp4')
   for j in (84,125,165,200):assert sha(folder/f'frames/s{j:04}.jpg')!=sha(folder/f'clean/s{j:04}.jpg')
  else:assert sha(mov)==sha(O/'motion33.mp4')
  dest=refs/f's{n}_motion.mp4'
  if not dest.exists() or sha(dest)!=sha(mov):shutil.copy2(mov,dest)
  assert sha(dest)==sha(mov)
  prompt=('只参考双方站位、机位与节拍。青年察觉异样，停步观察。小妖第一次跳扑被刀背架开，再次扑来时青年侧身让过，待它落地回身才挥刀。动作衔接与神态由现场表演完成。' if n==32 else '只参考双方站位、机位与节拍。叶妖隔着林间空地起势施风咒，青年迎风失衡，重新立稳，大妖这才跃近。用远景看清两者距离。风咒特效交由 Seedance 自主设计。')
  out.append(dict(scene=n,motion=rel(dest),sha=sha(dest),duration=30,frames=720,channels=0,referenceIntent='blocking_timing_camera_only',prompt=prompt))
 assert set(x.name for x in refs.iterdir())=={'s32_motion.mp4','s33_motion.mp4'}
 save(O/'handoff.json',dict(status='review_only_not_submitted',allowedMotion=out,block=[rel(O/'draft.mp4'),rel(O/'motion32.mp4')],renderEffects='Seedance',includePreviewAudio=False))
 (O/'cut.ffconcat').write_text('ffconcat version 1.0\nfile seedance/s32_motion.mp4\nfile seedance/s33_motion.mp4\n','utf8')
 run(['-f','concat','-safe','0','-i','cut.ffconcat','-map','0:v:0','-c','copy','-movflags','+faststart','combined.mp4'],O)
 assert len(info(O/'combined.mp4'))==1 and int(info(O/'combined.mp4')[0]['nb_frames'])==1440
 assert float(info(O/'combined.mp4')[0]['duration'])==60
 def digest(f):
  q=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',str(f)])
  return [float(v.split(b',')[0])for v in q.splitlines()if v.strip()and v[:1].isdigit()]
 t=digest(O/'combined.mp4')
 assert len(t)==1440 and max(abs(m/24-k)for m,k in enumerate(t))<.00002
 sample([('rev',O/'motion32.mp4',[82,132,157]),('ref',O/'combined.mp4',[82,132,157,400,546,606,850,928,958,1075,1205,1298])],'proofscreen',267,cols=3)
 print('references verified',flush=True)
if __name__=='__main__':
 inspect()
 refs()

