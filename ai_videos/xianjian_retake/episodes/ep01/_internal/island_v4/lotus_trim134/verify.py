from timeline import *
from concurrent.futures import ThreadPoolExecutor
def frames(f):
 rec=run('-xerror','-i',f,'-map','0:v:0','-fps_mode','passthrough','-f','framemd5','-').decode('ascii').splitlines()
 dat=[line.split(',') for line in rec if line and not line.startswith('#')]
 assert all(int(t[2])==j and int(t[3])==1 for j,t in enumerate(dat))
 return [t[-1].strip() for t in dat]
def loud(f):
 r=sp.run(['ffmpeg','-nostdin','-hide_banner','-i',str(f),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace').split('Summary:')[-1]
 return dict(zip(['LUFS','LRA','peak'],[float(re.search(k+r':\s+([-\d.]+)',r)[1]) for k in ['I','LRA','Peak']]))
def sound(f):return np.frombuffer(run('-i',f,'-vn','-ac',2,'-ar',48000,'-f','f32le','pipe:1'),dtype='<f4').reshape(-1,2)
with ThreadPoolExecutor(max_workers=3) as pool:
 j=[pool.submit(frames,q) for q in [mov,w/'A/cut.mp4',w/'B/cut.mp4']]
 a0=sound(mov)[:8340000]
 print('old',loud(mov),flush=True)
 z=j[0].result()
 assert len(z)==4170
 for num,(m,(b,n,_,label)) in enumerate(opts.items(),1):
  f=w/m/'cut.mp4';r=read(w/m/'cut.json')
  u=j[num].result()
  assert u==z[:a]+z[b:] and len(u)==r['totalFrames']
  streams=probe(f,'-show_entries','stream=codec_name,width,height,r_frame_rate,time_base,start_time,duration_ts,nb_frames,channels,sample_rate:format=duration')
  v,soundstream=streams['streams']
  assert [v['width'],v['height'],v['r_frame_rate'],v['time_base'],v['duration_ts']]==[1280,720,'24/1','1/12288',len(u)*512]
  assert soundstream['duration_ts']==len(u)*2000 and soundstream['channels']==2 and soundstream['sample_rate']=='48000'
  pts=probe(f,'-select_streams','v:0','-show_entries','packet=pts,dts,duration')['packets']
  assert sorted(row['pts']for row in pts)==list(range(0,len(u)*512,512)) and all(y['dts']-x['dts']==512 for x,y in zip(pts,pts[1:]))
  assert sha(f)==r['cut']
  audio=sound(f)[:len(u)*2000]
  src=np.concatenate((a0[:a*2000],a0[b*2000:]))
  def cc(x,y):return float(np.corrcoef(x.ravel(),y.ravel())[0,1])
  cor=[cc(src[:(a-30)*2000],audio[:(a-30)*2000]),cc(src[(a+30)*2000:],audio[(a+30)*2000:])]
  levels=loud(f);assert min(cor)>.99 and levels['peak']<-.1
  env=10*np.log10(1e-12+np.mean(audio[(a-24)*2000:(a+24)*2000].reshape(100,-1)**2,axis=1));assert env.min()>-55
  declick=float(np.abs(np.diff(audio[a*2000-8:a*2000+9],axis=0)).max())
  check=dict(probe=streams,sha256=sha(f),allDecodedFramesMatched=len(u),ptsExact=True,sampleCount=len(audio),audioCorrelation=cor,loudness=levels,join20msDb=[round(float(v),2)for v in env],joinSampleDelta=declick,newASR=False)
  write(w/m/'verified.json',check)
  print(m,len(u),cor,levels,env.min(),env.max(),declick,flush=True)
  img=w/m/'seam.jpg'
  if not img.exists():run('-ss','55.25','-i',f,'-vf','fps=4,scale=352:198,tile=4x5','-frames:v',1,'-q:v',2,img)
