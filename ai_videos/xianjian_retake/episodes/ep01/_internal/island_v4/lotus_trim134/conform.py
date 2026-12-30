from timeline import *
sr=48000
prev=i/'lotus_take128/cutB'
wav=i/'lotus_trial132/M020C/mix.wav'
base,hz=sf.read(wav,dtype='float32')
base128=sf.read(prev/'mix.wav',dtype='float32')[0]
assert hz==sr and base.shape==(4170*2000,2)
assert np.array_equal(base[1316*2000:1850*2000],base128[(1316+40)*2000:(1850+40)*2000])
del base128
# The old dialogue overlaps its own music by the end of the outgoing line.
# Keep direct audio only on the retained sides. Cross the two existing music stems
# separately, using the same source offsets/gains as the version-128 mix.
au=read(prev/'audio.json')
cue=[q for q in au['sources'] if isinstance(q['src'],dict)]
def source(st):
 f=Path(st['src']['src']);assert sha(f)==st['src']['sha']
 return np.frombuffer(run('-i',f,'-vn','-ac',2,'-ar',sr,'-f','f32le','pipe:1'),dtype='<f4').reshape(-1,2)
tracks=[source(st) for st in cue[:2]]
def score(k,at,lo,hi):
 st=cue[k]
 pos=at*2000+40*2000-round(st['start']*sr)
 loc=pos+round(st['src']['offset']*sr)
 return tracks[k][loc-lo:loc+hi]*(10.**(st['adjust']/20))
assert cue[0]['start']+cue[0]['length']-4.5 > (a+40)/24
assert abs(cue[1]['start']-59.5)<.001
def mix(b):
 # Preserve sync and existing production sound. The first statue's splash masks the cue change.
 lo,hi=int(.85*sr),int(.8*sr)
 x=np.concatenate((base[:a*2000],base[b*2000:]))
 start=a*2000-lo; end=a*2000+hi
 first,second=score(0,a,lo,hi),score(1,b,lo,hi)
 # At 67.583 the old score was ducked under the discarded aunt line, recover its exact envelope.
 gain=np.interp(np.arange(hi)/sr+(b-1622)/24,[0,.44],[.49,1]).astype('f')[:,None]
 orig=np.concatenate((first[:lo],second[lo:]*gain))
 direct=x[start:end]-orig
 # A tiny joint in the pond ambience. No outgoing voice or music from the removed mix.
 edge=round(sr*.008)
 fade=np.sin(np.linspace(0,np.pi/2,edge,dtype='f'))[:,None]
 direct[lo-edge:lo]*=fade[::-1];direct[lo:lo+edge]*=fade
 t=np.linspace(0,1,lo+hi,dtype='d')
 angle=(np.pi/2)*(3*t**2-2*t**3)
 new=first*np.cos(angle).astype('f')[:,None]+second*np.sin(angle).astype('f')[:,None]
 x[start:end]=direct+new
 assert np.array_equal(x[:start],base[:start]) and np.array_equal(x[end:],base[b*2000+hi:])
 assert np.max(np.abs(x[a*2000]-x[a*2000-1]))<.035
 return x,dict(outsideSamplesExact=True,sr=sr,master=wav.as_posix(),masterSHA=sha(wav),scoreA=cue[0],scoreB=cue[1],crossfadeSamples=[start,end],directSoundSourceSamples=[[0,a*2000],[b*2000,len(base)]],edgeSeconds=.008,delta=float(np.max(np.abs(x[a*2000]-x[a*2000-1]))))
def part(lo,hi):
 f=w/f'v{lo}_{hi}.mp4'
 if not f.exists():run('-ss',f'{lo/24:.10f}','-i',mov,'-map','0:v:0','-frames:v',hi-lo,'-c:v','copy',f)
 assert int(probe(f,'-select_streams','v:0','-show_entries','stream=nb_frames')['streams'][0]['nb_frames'])==hi-lo
 return f'file {f.name}\nduration {(hi-lo)/24:.10f}\n'
for m,(b,n,name,label) in opts.items():
 root=w/m;root.mkdir(exist_ok=True)
 pl=w/f'join{m}.ffconcat'
 pl.write_text('ffconcat version 1.0\n'+part(0,a)+part(b,4170),'utf8',newline='\n')
 x,info=mix(b)
 assert len(x)==(4170-b+a)*2000
 dest=root/'mix.wav'
 if not dest.exists():sf.write(dest,x,sr,subtype='FLOAT')
 assert np.array_equal(sf.read(dest,dtype='float32')[0],x)
 f=root/'cut.mp4'
 af=f"volume={au['gain']:.4f}dB,alimiter=limit=0.79:level=0:attack=5:release=85:latency=1"
 if not f.exists():run('-f','concat','-safe',0,'-i',pl,'-i',dest,'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',af,'-c:a','aac','-b:a','256k','-movflags','+faststart','-movie_timescale',48000,f)
 receipt=dict(source=s['sha256'],cut=sha(f),title=label,removedKeys=[r['key'] for r in items[26:n-1]],removedFrames=[a,b],retainedFrames=[[0,a],[b,4170]],totalFrames=4170-b+a,totalTime=len(x)/sr,unlocked=True,mix=info,masterFilter=af,usage='preview-only',budget=budget(m))
 write(root/'cut.json',receipt)
 print(m,receipt['totalTime'],receipt['cut'],receipt['removedKeys'],list(receipt['budget'].values())[:6],flush=True)
