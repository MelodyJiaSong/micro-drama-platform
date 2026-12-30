from assemble import *
import soundfile as sf
sr=48000
def pcm(path):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(path),'-vn','-ar','48000','-ac','2','-f','f32le','-']),dtype='<f4').copy().reshape(-1,2)
def rms(x):return round(10.*np.log10(1e-12+float(np.mean(x**2))),2)
def amp(db):return 10.**(db/20)
def fade(x,a,b):
 for dur,p in ((a,x),(b,x[::-1])):
  n=min(len(p),round(sr*dur))
  if n:p[:n]*=np.sin(np.linspace(0,np.pi/2,n,dtype='f'))[:,None]
 return x
def loud(f):
 r=sp.run(['ffmpeg','-hide_banner','-nostdin','-i',str(f),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace').split('Summary:')[-1]
 return dict(zip(['LUFS','LRA','peak'],[float(re.search(s+r':\s+([-\d.]+)',r)[1]) for s in ['I','LRA','Peak']]))
def remix(p):
 ss=read(p/'slots.json');end=ss[-1]['next']/24;total=ss[-1]['next']*2000
 direct=np.zeros((total,2),'f');music=direct.copy()
 starts={int(s['k'][1:]):s['frame']/24 for s in ss}
 orig=sf.read(L/'native.wav',dtype='float32')[0]
 records=[]
 def put(dest,start,x,db,a,b,label):
  i=round(start*sr);u=x[:total-i].copy()
  change=0 if db is None else min(10,db-rms(u))
  dest[i:i+len(u)]+=fade(u*amp(change),a,b)
  records.append(dict(src=label,start=start,length=len(u)/sr,adjust=change))
 for j,z in enumerate(ss):
  k=int(z['k'][1:]);a,b=z['src']*2000,z['end']*2000
  same=lambda idx:0<=idx<len(ss)and ss[idx]['old']and z['old']and ss[idx]['srcKey']==z['srcKey']and (z['src']==ss[idx]['end']or z['end']==ss[idx]['src'])
  src=orig if z['old']else pcm(z['path']);weight=None
  if not z['old']:
   weight={20:-21.4,24:-34,25:-34,26:-23.5,30:-21,31:-21,35:-24.8,42:-29,44:-21.5,46:-24.2,65:-24.7}.get(k,-29.5)
  if k==19:
   src=pcm(W/'M021/original.mp4');b=b-a;a=0;weight=-33
  if k==66:
   a=max(a,round(155.56*sr))
  put(direct,starts[k],src[a:b],weight,0 if same(j-1)else .026,0 if same(j+1)else .046,z['k'])
 # The six-statue instruction, extracted from the first cut, is confined to this memory.
 put(direct,starts[24]-.30,orig[round(48.53*sr):round(52.88*sr)],None,.08,.13,'115 · 破天锤交代')
 # Reinforce the break with recorded stone chips. No synthesized audio.
 put(direct,starts[64]+.57,pcm(W/'M046/original.mp4')[round(.24*sr):round(2.33*sr)],-26,.03,.49,'M046 · 石屑落地')
 put(direct,starts[64]+.94,orig[round(128.46*sr):round(129.92*sr)],-30,.1,.35,'115 · 碎石余响')
 air=[pcm(W/f'M{i:03}/original.mp4') for i in [5,14,21,12,4]]
 j=0;t=4.61
 while t<starts[76]:
  put(direct,t,air[j%5][:round(sr*3.76)],-39.7,.57,.6,'水面底声')
  t+=3.24;j+=1
 stems=read(I/'half114/sound.json')['score']
 for i,(a,b,vol,up,down) in enumerate([(.32,63.85,-27.85,3.4,4.5),(59.5,starts[71]+3.8,-27.6,4.45,5.1),(starts[71]-1.3,end,-27.2,5.0,3.48)]):
  st=stems[i];assert sha(st['src'])==st['sha']
  x=pcm(st['src']);a0=round(st['offset']*sr)
  put(music,a,x[a0:a0+round((b-a)*sr)],vol,up,down,st)
 for a,b in [(18.42,20.1),(21.61,23.62),(starts[17],starts[19]),(starts[20]+1.7,starts[21]),(starts[24]-.18,starts[26]),(starts[30]+1.1,starts[32]),(starts[44]+1.63,starts[45]),(starts[57],starts[61]),(starts[78]-.12,starts[79]+.25)]:
  i=round((a-.28)*sr);j=round((b+.44)*sr)
  music[i:j]*=np.interp(np.arange(i,j)/sr,[a-.28,a,b,b+.44],[1,.49,.49,1])[:,None]
 a,b=starts[64],starts[69];i=round(a*sr);j=round((b+.9)*sr)
 music[i:j]*=np.interp(np.arange(i,j)/sr,[a,a+.52,a+.97,a+2.41,b,b+.9],[1,.94,.41,.42,.71,1])[:,None]
 track=p/'mix.wav';sf.write(track,fade(direct+music,.053,.64),sr,subtype='FLOAT')
 g=-19.9-loud(track)['LUFS'];out=p/'cut.mp4'
 write(p/'audio.json',dict(gain=g,sources=records,original=sha(L/'native.wav')))
 print('mix ready',g,flush=True)
 for _ in range(120):
  if (p/'picture.mp4').is_file()and sp.run(['ffprobe','-v','quiet','-i',p/'picture.mp4'],capture_output=True).returncode==0:break
  time.sleep(2)
 sp.run(['ffmpeg','-v','error','-nostdin','-i',p/'picture.mp4','-i',track,'-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={g:.4f}dB,alimiter=limit=0.79:level=0:attack=5:release=85:latency=1','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True)
 probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration,sample_rate,channels,start_time,nb_frames','-of','json',str(out)]))['streams']
 assert int(probe[0]['nb_frames'])==ss[-1]['next']and all(abs(float(t['duration'])-end)<.05 for t in probe)
 levels=loud(out);write(p/'cut.json',dict(slots=ss,sha=sha(out),at=utc(),streams=probe,seconds=end,levels=levels))
 print(end,levels,probe,flush=True)
if __name__=='__main__':remix(W/sys.argv[1])
