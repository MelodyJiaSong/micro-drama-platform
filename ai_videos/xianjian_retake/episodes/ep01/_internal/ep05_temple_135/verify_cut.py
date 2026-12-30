"""Decode all deliverables without touching the source takes. Compare edit and review tracks."""
from film import *
import numpy as np
import hashlib
def output(p,*args):
 return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2','-i',str(p),*map(str,args)])
def samples(p):
 return np.frombuffer(output(p,'-vn','-map','0:a:0','-ar','24000','-ac','2','-f','f32le','-'),'f4').reshape(-1,2)
def pictures(p):
 both=p in (PAIR,FOCUSPAIR)
 full=p in (FILM,PAIR)
 c=round(MASTER*24) if full else 0
 # Preserve each exposure, take a small luminance print of the full frame (and each panel).
 w=640 if both else 320
 chain=f'trim=start_frame={c}:end_frame={c+720},scale={w}:180:flags=area,format=gray'
 blob=output(p,'-an','-map','0:v:0','-vf',chain,'-fps_mode','passthrough','-threads:v','1','-f','rawvideo','-')
 frames=np.frombuffer(blob,'u1').reshape(720,180,w)
 parts=np.split(frames,2 if both else 1,axis=2)
 result=[]
 for panel in parts:
  hashes=[hashlib.sha256(img.tobytes()).digest()for img in panel]
  minimum=np.min(np.mean(panel,axis=(1,2)))
  avg=np.mean(np.abs(np.diff(panel.astype('i2'),axis=0)),axis=(1,2))
  row={'unique':len(set(hashes)),'nonzeroDeltas':int(np.count_nonzero(avg)),
   'minY':round(float(minimum),2),'minDelta':round(float(np.min(avg)),6),'maxDelta':round(float(np.max(avg)),4),'sequence':hashlib.sha256(b''.join(hashes)).hexdigest()}
  assert minimum>2 and row['unique']==720 and row['nonzeroDeltas']==719,(p,row)
  result.append(row)
 return parts,result
def audio_clip(p,full):
 wave=MIX/('full.wav'if full else'lesson.wav')
 expected=round(24000*(END if full else 30))
 src=samples(wave);dst=samples(p)
 assert len(src)==expected and abs(len(dst)-expected)<960
 x=src[:min(len(src),len(dst))].astype('f8');y=dst[:len(x)].astype('f8')
 err=np.mean((x-y)**2)
 snr=10*np.log10(np.mean(x**2)/max(1.e-20,err))
 db=20*np.log10(np.max(np.abs(y)));rms=20*np.log10(np.sqrt(np.mean(y*y)))
 assert snr>15 and db<0,(p,db,snr)
 block=2400
 def levels(x):return np.sqrt(np.mean(x[:len(x)//block*block].reshape(-1,block*2)**2,axis=1))
 corr=np.corrcoef(levels(x),levels(y))[0,1]
 assert corr>.998
 return dict(rms=round(rms,3),peak=round(db,3),signalToError=round(float(snr),2),rmsCorrelation=round(float(corr),7),fingerprint=hashlib.sha256(dst.tobytes()).hexdigest())
def run():
 records=[]
 refs=[]
 for video_path in [PREVIZ,motion(IDX),FOCUSPAIR,FILM,PAIR,COMPARISON]:
  is_full=video_path in (FILM,PAIR)
  spec=probe(video_path);v=spec['streams'][0]
  count=int(v['nb_frames'])
  assert count==(3030 if is_full else 720)and v['r_frame_rate']=='24/1'
  assert len(spec['streams'])==(1 if video_path==motion(IDX)else 2)
  panels,info=pictures(video_path)
  if len(refs)<2:refs.extend(panels)
  diffs=[]
  if video_path in (FOCUSPAIR,FILM,PAIR):
   for i,panel in enumerate(panels):
    d=np.mean(np.abs(panel.astype('i2')-refs[i]),axis=(1,2))
    diffs.append([round(float(np.mean(d)),3),round(float(np.max(d)),3)])
    assert np.max(d)<14,(video_path,diffs[-1])
  audio=audio_clip(video_path,is_full)if video_path!=motion(IDX)else {}
  entry={'file':video_path.as_posix(),'digest':sha(video_path),'frames':count,'lesson':info,'projectionDiff':diffs,'audio':audio}
  records.append(entry)
  print(video_path.name,count,[x['unique'] for x in info],diffs,audio.get('rmsCorrelation','silent'),flush=True)
  put(A/'decoded.json',records)
 assert records[0]['audio']['fingerprint']==records[2]['audio']['fingerprint']==records[5]['audio']['fingerprint']
 assert records[3]['audio']['fingerprint']==records[4]['audio']['fingerprint']
 print('PASS all six files')
if __name__=='__main__':run()
