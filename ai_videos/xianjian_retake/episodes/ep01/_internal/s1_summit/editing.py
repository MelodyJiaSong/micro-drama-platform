"""The actual cuts are at 24 fps. All bounds are left-closed, right-open.
Audio edits can continue across a picture cut. No guide images are media sources."""
from screen import *
from scipy.signal import butter,sosfilt
from functools import lru_cache
from tools.subtitle_style import SubtitleStyle
FPS=24; SR=48000; SMP=SR//FPS
stage=work/'edit'
stage.mkdir(exist_ok=True)
release=ep/'previews'/'s1_summit_cut'
package=release/'_internal'
def frames(seconds):return int(round(seconds*FPS))
def amp(db):return 10**(db/20.)
def peak(a):return 20*math.log10(max(float(np.max(abs(a))),1e-8))
def level(a):
    pad=len(a)%4800
    power=np.mean(np.square(a[:len(a)-pad].reshape(-1,9600)),axis=1)
    return 10*math.log10(float(np.percentile(power,84))+1e-10)
def loud(a):
    raw=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-v','info','-f','f32le','-ar','48000','-ac','2','-i','-','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=a.astype('float32').tobytes(),stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,check=True)
    log=raw.stderr.decode('utf-8','replace').rsplit('Summary:',1)[-1]
    return float(re.search(r'I:\s*(-?[\d.]+) LUFS',log)[1]),float(re.search(r'Peak:\s*(-?[\d.]+) dBFS',log)[1])
@lru_cache(None)
def path(k):
    if isinstance(k,str) and re.fullmatch('(g|st)\\d+',k):return clip(k)
    return root/k
def decode(f,ss=0,duration=None,af='anull'):
    return np.frombuffer(ffcmd('-ss',ss,'-i',f,*(['-t',duration] if duration else []),'-vn','-af',af,'-ac',2,'-ar',SR,'-f','f32le','-'),np.float32).reshape(-1,2).copy()
@lru_cache(13)
def sourceaudio(k):
    return decode(path(k),af='highpass=f=56')
def read_audio(k,start,duration):
    a=sourceaudio(k);l=round(start*SR);n=round(duration*SR)
    y=np.zeros((n,2),np.float32)
    l0=max(-l,0);l1=min(len(a)-l,n)
    if l1>l0:y[l0:l1]=a[l+l0:l+l1]
    return y
def timestr(t):
    ms=int(round(max(0,t)*1000));seconds,ms=divmod(ms,1000);minutes,seconds=divmod(seconds,60);h,m=divmod(minutes,60)
    return f'{h:02}:{m:02}:{seconds:02},{ms:03}'
def write_caps(cues,target):
    assert all(0<=u[0]<u[1] and u[1]<=v[0]+.0005 for u,v in zip(cues,cues[1:]+[[1000]]))
    target.write_text(''.join(f'{i+1}\n{timestr(a)} --> {timestr(b)}\n{t}\n\n' for i,(a,b,t) in enumerate(cues)),encoding='utf8',newline='\n')
def fades(y,t1,t2):
    for x,seconds in [(y,t1),(y[::-1],t2)]:
        n=min(len(y),round(SR*seconds))
        if n>0:x[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2
    return y
def add(bus,at,y):
    i=round(at*SR);l,r=max(-i,0),min(len(bus)-i,len(y))
    if r>l:bus[i+l:i+r]+=y[l:r]
def envelope(y,points):
    if points:
        a,b=zip(*sorted(points))
        y*=10**(np.interp(np.arange(len(y))/SR,a,b)[:,None]/20.)
    return y
def rate(y,speed):
    if speed==1:return y
    command=['ffmpeg','-hide_banner','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','atempo=%.8f'%speed,'-f','f32le','-']
    return np.frombuffer(subprocess.check_output(command,input=y.astype(np.float32).tobytes()),np.float32).reshape(-1,2).copy()
def outputwav(x,target):
    subprocess.run(['ffmpeg','-hide_banner','-y','-nostdin','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',str(target)],input=x.astype('float32').tobytes(),check=True)
class Cut:
    def __init__(self):self.edits=[];self.frame=0;self.files={};self.notes=[]
    def put(self,k,i=0,o=None,*,length=None,grade='',zoom=1,pan=.5,tilt=.5,comment=''):
        f=path(k)
        stream=next(x for x in probe(f)['streams'] if x.get('width'))
        limit=frames(float(stream['duration']))
        i=frames(i)
        o=frames(o) if o is not None else limit
        assert 0<=i<o<=limit,(k,i,o,limit)
        n=frames(length) if length else o-i
        ops=['fps=24',f'trim=start_frame={i}:end_frame={o}',f'setpts=(PTS-STARTPTS)*{n}/{o-i}']
        if zoom!=1:
            w=int(640/zoom)*2;h=int(360/zoom)*2
            ops.extend([f'crop={w}:{h}:{round((1280-w)*pan)}:{round((720-h)*tilt)}','scale=1280:720:flags=lanczos'])
        if grade:ops.append(grade)
        ops+=['fps=24','tpad=stop=3:stop_mode=clone','trim=end_frame='+str(n),'setsar=1','format=yuv420p']
        self.files[k]=dict(sha256=sha(f),file=rel(f))
        d=dict(key=k,start=self.frame,end=self.frame+n,srcIn=i,srcOut=o,filters=','.join(ops),why=comment)
        self.edits.append(d);self.frame+=n
        return d['start']/FPS
    @property
    def total(self):return self.frame/FPS
    def piece(self,r):
        key=r['key']; identity=hashlib.sha256(json.dumps([self.files[key],r],sort_keys=True).encode()).hexdigest()[:15]
        out=stage/(Path(key).stem+'_'+identity+'.mp4')
        if not out.exists():
            part=out.with_suffix('.temp.mp4')
            ffcmd('-y','-i',path(key),'-an','-filter_threads',2,'-vf',r['filters'],'-c:v','libx264','-crf',13,'-preset','veryfast','-g',24,'-threads',3,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale',24000,part)
            assert int(probe(part)['streams'][0]['nb_frames'])==r['end']-r['start'],r
            part.replace(out)
        return out
    def picture(self):
        with ThreadPoolExecutor(max_workers=3) as pool:
            videos=list(pool.map(self.piece,self.edits))
        concat=stage/'join.txt'
        concat.write_text(''.join("file '"+f.name+"'\n" for f in videos),encoding='utf8')
        ffcmd('-y','-f','concat','-safe',0,'-i',concat,'-c','copy',stage/'picture.mp4')
        assert int(probe(stage/'picture.mp4')['streams'][0]['nb_frames'])==self.frame
    def sound(self):
        self.bus=np.zeros((self.frame*SMP,2),np.float32)
    def track(self,k,at,start,duration,db=-20,fade=(.024,.024),points=None,speed=1,manual=False,why=''):
        data=read_audio(k,start,duration)
        db0=0 if manual else level(data)
        data=rate(data,speed)
        fades(data,*fade);envelope(data,points)
        add(self.bus,at,data*amp(db-db0))
        self.notes.append(dict(file=rel(path(k)),at=at,source=start,duration=duration,adjustment=round(float(db-db0),3),envelope=points,fade=fade,speed=speed,why=why))
    def mix(self):
        y=self.bus
        il,tp=loud(y);print('raw',il,tp)
        gain=-16-il
        y*=amp(gain)
        # Keep room ambience and avoid pumping. Limit only stray impacts.
        from scipy.ndimage import maximum_filter1d,uniform_filter1d
        mx=np.max(abs(y),axis=1)
        ceiling=.78
        trim=1/np.maximum(1,maximum_filter1d(mx,size=3001)/ceiling)
        trim=uniform_filter1d(trim,size=2601)
        y*=trim[:,None]
        fades(y,.036,.13)
        l,p=loud(y)
        print('mix',l,p,flush=True)
        save(stage/'mix.json',dict(tracks=self.notes,gain=gain,LUFS=l,truePeak=p))
        outputwav(y,stage/'mix.wav')

