from plates import *
import re,shutil,soundfile as sf
sr=48000
def pcm(path):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-i',str(path),'-map','0:a:0','-ar',str(sr),'-ac','2','-f','f32le','-']),dtype='<f4').copy().reshape(-1,2)
def rms(x):return round(10.*np.log10(1e-12+float(np.mean(x**2))),2)
def amp(db):return 10.**(db/20)
def fade(x,a,b):
 for dur,p in ((a,x),(b,x[::-1])):
  n=min(len(p),round(sr*dur))
  if n:p[:n]*=np.sin(np.linspace(0,np.pi/2,n,dtype='f'))[:,None]
 return x
def loud(f):
 r=sp.run(['ffmpeg','-hide_banner','-nostdin','-i',str(f),'-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace').split('Summary:')[-1]
 return dict(zip(['LUFS','LRA','peak'],[float(re.search(s+r':\s+([-\d.]+)',r)[1]) for s in ['I','LRA','Peak']]))
def build(keys):
 slots=[];total=0
 if 'M018'in keys and 'M018p'in read(W/'alternates.json'):keys.insert(keys.index('M018'),'M018p')
 if 'M003'in keys and 'M003p'in read(W/'alternates.json'):keys.insert(keys.index('M003'),'M003p')
 for k in keys:
  a,b=window(k);v=file(k);alt=read(W/'alternates.json')if(W/'alternates.json').is_file()else {}
  srcKey=k
  if k in alt:
   srcKey,a,b=alt[k][:3]
   orig=next(x for x in read(I/'lotus_take115/edit35/cut.json')['slots']if x['key']==srcKey)
   v=Path(orig['source']);assert sha(v)==orig['sha']and b<=orig['srcEnd']
  assert v.is_file()and b-a>=7,k
  if k in alt:pass
  elif k in cache:assert sha(v)==cache[k]['sha']and b<=cache[k]['frameCount']
  else:
   info=read(W/k/'video.json');assert info['sha']==sha(v)and b<=info['frames'] and info['sid']==receipts()[k]['receipt']['submit_id']
   assert k in read(W/'trims.json')
  picturepath=v;grades=read(W/'grades.json')if(W/'grades.json').exists()else {}
  if k in grades and srcKey==k:
   picturepath=W/k/(grades[k]+'.mkv');rc=read(picturepath.with_suffix('.json'));assert rc['source']==sha(v) and rc['sha']==sha(picturepath)
  slots.append(dict(k=k,srcKey=srcKey,graded=picturepath.as_posix(),path=v.as_posix(),digest=sha(v),src=a,end=b,frame=total,next=total+b-a))
  total+=b-a
 return slots
def picture(s,root):
 path=root/'picture.mp4'
 proc=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-f','rawvideo','-pixel_format','yuv420p','-s','1280x720','-framerate','24','-i','pipe:0','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-threads','5','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(path)],stdin=sp.PIPE)
 try:
  for z in s:
   profile=read(W/'color.json') if (W/'color.json').exists()else {}
   adjust=profile.get(z['k'],'')
   if adjust:adjust+=','
   sub=sp.Popen(['ffmpeg','-v','error','-nostdin','-threads','3','-i',z['graded'],'-an','-vf',f"trim=start_frame={z['src']}:end_frame={z['end']},settb=1/24,setpts=N,{adjust}format=yuv420p",'-fps_mode','passthrough','-c:v','rawvideo','-threads','1','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
   n=0
   while c:=sub.stdout.read(1024*1024):proc.stdin.write(c);n+=len(c)
   assert sub.wait()==0 and n==(z['end']-z['src'])*1280*720*3//2,(z,n)
 finally:proc.stdin.close();rc=proc.wait()
 assert rc==0
def sound(slots,root):
 n=slots[-1]['next']*2000
 direct=np.zeros((n,2),'f');score=direct.copy()
 starts={z['k']:z['frame']/24 for z in slots};stop=n/sr
 stems=read(I/'half114/sound.json')['score'];music=[]
 def bed(j,start,out,db,fadein,fadeout):
  if start>=stop:return
  info=stems[j];assert sha(info['src'])==info['sha']
  x=pcm(info['src'])[round(info['offset']*sr):]
  lo=round(start*sr);hi=min(lo+len(x),round(out*sr),n)
  x=x[:hi-lo];x*=amp(db-rms(x))
  score[lo:hi]+=fade(x,fadein,fadeout)
  music.append(dict(source=info,start=start,end=hi/sr,rms=db))
 bed(0,.32,63.85,-27.85,3.4,3.94 if stop>63.85 else 1.7)
 if stop>59.91:
  t=starts.get('M071',stop+5)
  bed(1,59.91,t+3,-27.3,3.94,4.5)
  if t<stop:bed(2,t-1.5,stop,-27.6,4.5,3.1)
 adjustments=read(W/'sound.json') if (W/'sound.json').exists() else {}
 speech=[];fx=[]
 def dip(a,b):
  u=max(0,round((a-.27)*sr));v=min(n,round((b+.38)*sr))
  score[u:v]*=np.interp(np.arange(u,v)/sr,[a-.27,a,b,b+.38],[1,.48,.48,1])[:,None]
 for i,z in enumerate(slots):
  k=z['k'];lo,hi=z['frame']*2000,z['next']*2000
  x=pcm(z['path']);a,b=z['src']*2000,z['end']*2000
  if k=='M018p':
   # The insert has speech in its original audio. Use only the water rush from this shoot.
   src=file('M021');assert sha(src)==read(W/'M021/video.json')['sha']
   x=pcm(src);a=round(.55*sr);b=a+hi-lo;z.update(water=sha(src),waterIn=.55)
  assert b-len(x)<3400,k
  extra=adjustments.get(k,{})
  window=x[a:b];srcdb=rms(window);voiced=k in {'M008','M009','M011','M017','M018','M020','M030','M031','M044','M057','M079'} or extra.get('speech',False)
  if k in cache:change=extra.get('gain',0)
  else:
   target=-21.5 if voiced else -25.0 if k in {'M025','M026','M027','M035','M037','M038','M045','M046','M054','M055','M063','M064','M065','M072','M073'} else -29.5
   change=extra.get('gain',min(6,target-srcdb))
  z.update(nativeDb=srcdb,gain=round(change,2))
  window*=amp(change)
  if voiced:
   d=extra.get('dip',[0,(hi-lo)/sr]);speech.append([k,lo/sr+d[0],lo/sr+d[1]])
  prev=slots[i-1]['k']if i else '-';nxt=slots[i+1]['k']if i+1<len(slots)else '-'
  contiguous={('M001','M002'),('M008','M009'),('M050','M051')}
  fade(window,0 if (prev,k)in contiguous else extra.get('in',.035),0 if (k,nxt)in contiguous else extra.get('out',.062))
  direct[lo:lo+len(window)]+=window
 if 'M018'in starts and 'M019'in starts:
  voicepath=file('M018');assert sha(voicepath)==read(W/'M018/video.json')['sha']
  frag=pcm(voicepath)[int(2.925*sr):int(3.985*sr)]
  a=starts['M019']-.59;lo=round(a*sr)
  direct[lo:lo+len(frag)]+=fade(frag,.09,.115)*amp(min(5.,-20.85-rms(frag)))
  speech.append(['M018-original',a+.10,a+.99])
 if 'M024'in starts:
  h=I/'production45'
  def extract(f):return sf.read(h/f,start=4230*2000+round(42.97*sr),stop=4230*2000+round(47.25*sr),dtype='float32')[0]
  voice=extract('assembly/live_mix.wav')-extract('underscore.wav')
  a=starts['M024']-.48;lo=round(a*sr);voice=voice[:n-lo]
  direct[lo:lo+len(voice)]+=fade(voice,.09,.14)*amp(-21.15-rms(voice))
  speech.append(['memory',a,a+len(voice)/sr])
 # Carry the island room tone under each side of the moving cuts, including forest exit.
 if 'M022'in starts:
  inputs=['M005','M014','M021','M012','M004']
  for j,(start,duration,col)in enumerate([(4.58,3.60,0),(8.1,3.4,1),(11.25,3.15,0),(14.14,3.43,1),(17.2,3.0,2),(20.2,3.37,0),(23.0,3.5,1),(26.32,3.72,0),(29.85,3.1,2),(32.2,3.84,1),(36,3.25,0),(39.1,3.7,1),(42,3.74,0)]):
   src=file(inputs[col]);assert sha(src)==read(W/inputs[col]/'video.json')['sha']
   clip=pcm(src)[0:int(sr*duration)]
   lo=round(start*sr);clip=clip[:n-lo]
   direct[lo:lo+len(clip)]+=fade(clip,.55,.62)*amp(-39.5-rms(clip))
 for _,a,b in speech:dip(a,b)
 y=fade(score+direct,.055,.56);wav=root/'mix.wav';sf.write(wav,y,sr,subtype='FLOAT')
 gain=-19.8-loud(wav)['LUFS']
 sp.run(['ffmpeg','-v','error','-nostdin','-i',root/'picture.mp4','-i',wav,'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f'volume={gain:.4f}dB,alimiter=limit=0.79:level=0:attack=5:release=85:latency=1','-c:a','aac','-b:a','256k','-movflags','+faststart',root/'cut.mp4'],check=True)
 return dict(music=music,spoken=speech,gain=gain,levels=loud(root/'cut.mp4'))
def cut(name,keys):
 p=W/name;p.mkdir(exist_ok=False)
 s=build(keys);write(p/'sources.json',s);picture(s,p);meta=sound(s,p)
 out=p/'cut.mp4';probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration,sample_rate,channels,start_time,nb_frames','-of','json',str(out)]))['streams']
 duration=s[-1]['next']/24
 assert int(probe[0]['nb_frames'])==s[-1]['next']and all(abs(float(st['duration'])-duration)<.05 for st in probe)
 sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',out,'-f','null','-'],check=True)
 write(p/'cut.json',dict(slots=s,sha=sha(out),at=utc(),streams=probe,seconds=duration,**meta));print(name,duration,meta['levels'])
if __name__=='__main__':cut(sys.argv[1],[f'M{i:03}' for i in range(1,int(sys.argv[2])+1)])
