from frames import *
from story import *
import soundfile as sf, tempfile
from scipy.signal import resample_poly
rate=44100
roles=['李逍遥','赵灵儿','林月如','巫后','阿奴','盖罗娇']
teams=list(struct.iter_unpack('<5H',data[2]))
def names(t):
    z=Counter([words[i] or '敌'+str(i) for i in teams[t] if i and i<len(words)])
    return safe('、'.join(k+(f'×{v}'if v>1 else '')for k,v in z.items()) or f'敌队{t}')
@lru_cache(maxsize=384)
def fx(i):
    p=B/'游戏音效_WAV'/f'{abs(i):03d}.wav'
    if not p.is_file():return np.zeros((0,1),np.float32)
    y,hz=sf.read(p,dtype='float32',always_2d=True)
    if hz!=rate:y=resample_poly(y,rate,hz,axis=0)
    return y
@lru_cache(maxsize=6)
def tune(i):
    p=B/'MIDI演奏_WAV'/f'{abs(i):03d}.wav'
    if not p.is_file():return np.zeros((0,2),np.float32)
    y,hz=sf.read(p,dtype='float32',always_2d=True)
    assert hz==rate
    return y
def samples(ms):return int(round(ms*rate/1000))
class Mixer:
    def __init__(self,items):
        self.m=[];self.s=[]
        for e in items:
            if e.k=='music':
                if self.m and self.m[-1].a==e.a and e.b and self.m[-1].b:continue
                self.m.append(e)
            elif e.k=='sfx':self.s.append(e)
        self.mt=[x.t for x in self.m];self.st=[x.t for x in self.s]
    def render(self,t,dur,mode='mix'):
        n=samples(dur);a=np.zeros((n,2),'float32')
        if mode!='fx':
            for j in range(max(0,bisect.bisect_right(self.mt,t)-1),bisect.bisect_left(self.mt,t+dur)):
                e=self.m[j]
                if not e.a:continue
                y=tune(e.a)
                if not len(y):continue
                hi=n if j+1>=len(self.m) else min(n,samples(self.mt[j+1]-t))
                offset=samples(e.t-t);lo=max(0,offset)
                fade=min(samples(e.c//2),samples(1200))
                while lo<hi:
                    p=lo-offset
                    if not e.b and p>=len(y):break
                    p%=len(y);r=min(hi-lo,len(y)-p)
                    a[lo:lo+r]+=y[p:p+r]*.34;lo+=r
                if fade and offset+fade>0:
                    b=max(0,offset);z=min(hi,offset+fade)
                    if z>b:a[b:z]*=((np.arange(b,z,dtype='float32')-offset)/fade)[:,None]
                if j+1<len(self.m):
                    z=samples(self.mt[j+1]-t)
                    fade=min(samples(self.m[j+1].c//2) or 512,max(0,z-offset))
                    b=max(0,z-fade)
                    if fade and hi>b:a[b:hi]*=((z-np.arange(b,hi,dtype='float32'))/fade)[:,None]
        if mode!='music':
            for e in self.s[bisect.bisect_left(self.st,t-30000):bisect.bisect_left(self.st,t+dur)]:
                if not e.a:continue
                y=fx(e.a);p=samples(e.t-t);b=max(0,p);z=min(n,p+len(y))
                if z>b:a[b:z]+=y[b-p:z-p]*.60
        m=min(n//3,350)
        a[:m]*=np.linspace(0,1,m,dtype='float32')[:,None];a[-m:]*=np.linspace(1,0,m,dtype='float32')[:,None]
        np.clip(a,-.98,.98,out=a)
        return a
def mp4(f,m,t,z,path,mode='mix',sz=3,force=False):
    if path.exists() and not force:return
    mkdir(path.parent)
    n=max(1,math.ceil((z-t)/40));d=n*40
    tmp=here/f'encode{os.getpid()}_{id(m)}'
    wav=tmp.with_suffix('.wav');video=tmp.with_suffix('.mp4')
    try:
        sf.write(wav,m.render(t,d,mode),rate)
        proc=sp.Popen(['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-pixel_format','bgra','-video_size','320x200','-framerate','25','-i','pipe:0','-i',str(wav),'-vf',f'scale=iw*{sz}:ih*{sz}:flags=neighbor,setsar=1,format=yuv420p','-c:v','libx264','-crf','12','-preset','veryfast','-threads','5','-c:a','aac','-b:a','192k','-movflags','+faststart',str(video)],stdin=sp.PIPE)
        try:
            for q in range(t,t+d,40):
                proc.stdin.write(f.frame(f.at(q)))
        finally:
            proc.stdin.close()
            if proc.wait()!=0:raise ValueError(path)
        video.replace(path)
    finally:wav.unlink(missing_ok=True)
def fights(log):
    b=None;index=0
    for e in log:
        if e.k=='battle':index+=1;b=SimpleNamespace(x=e,num=index,events=[],result=None)
        elif b is not None:
            if e.k=='result':b.result=e
            if e.k in ('back','reset','complete'):
                b.z=e
                yield b;b=None
            elif e.k in ('player','foe','foemagic'):b.events.append(e)
def cuts(b):
    a=b.events;enemy=''
    for i,x in enumerate(a):
        if x.k=='foe':
            enemy=words[x.a] if x.a<len(words) else '敌方'
            continue
        if x.k=='foemagic':name=enemy or '敌方';k=x.a;group='敌方技能'
        elif x.b in (3,4,6,7):
            name=roles[x.a];k=x.c;group={3:'我方技能',4:'合体技',6:'投掷',7:'道具'}[x.b]
        else:continue
        w=words[k] if 0<k<len(words) else ''
        if not w:w=group+str(k)
        z=next((v.t for v in a[i+1:]if v.k!='foemagic' and v.t>x.t+150),b.result.t if b.result else b.z.t)
        yield SimpleNamespace(t=max(b.x.t,x.t-160),z=min(b.z.t,max(x.t+600,z+80)),x=x,name=name,kind=group,k=k,w=w,n=i+1)
def bpath(b):
    return C/'战斗实录'/f'B{b.num:04d}_{"首领_"if b.x.b else ""}{names(b.x.a)}.mp4'
def cpath(b,u):
    return C/'招式特写'/u.kind/f'{u.k:03d}_{safe(u.w)}'/f'B{b.num:04d}_{u.n:03d}_{safe(u.name)}_{safe(u.w)}.mp4'
def batches(loc='part01',start=1,end=100000,filter='both',force=False):
    f=Frames(loc);m=Mixer(f.logs)
    bs=[b for b in fights(f.logs) if start<=b.num<=end]
    print(loc,len(bs),f.n,'frames',flush=True)
    for b in sorted(bs,key=lambda b:(not bool(b.x.b),b.num)):
        p=bpath(b)
        if filter!='b': 
            for u in cuts(b):
                mp4(f,m,u.t,u.z,cpath(b,u),'fx',force=force)
        if filter!='s':
            mp4(f,m,max(0,b.x.t-160),min(f.ts[-1]+40,b.z.t+160),p,force=force)
        print(b.num,names(b.x.a),round((b.z.t-b.x.t)/1000,1),len(list(cuts(b))),flush=True)
    f.close()
def indexes(loc):
    rows=[];cs=[]
    for b in fights(logs(loc)):
        p=bpath(b);x=b.x
        if p.is_file():rows.append([b.num,stamp(x.t),stamp(b.z.t),x.s,x.a,names(x.a),'首领'if x.b else '普通', x.c,b.result.a if b.result else '',rel(p)])
        for u in cuts(b):
            p=cpath(b,u)
            if p.is_file():cs.append([b.num,u.n,u.kind,u.name,u.w,u.k,stamp(u.t),stamp(u.z),x.s,names(x.a),rel(p)])
    table(C/'战斗索引.csv','场次 开始 结束 场景 敌队号 对手 标志 战斗背景 结果码 相对路径',rows)
    table(C/'招式索引.csv','场次 动作序号 类型 发起者 招式或道具 编号 开始 结束 场景 对手 相对路径',cs)
    print(len(rows),len(cs),flush=True)
if __name__=='__main__':batches(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4] if len(sys.argv)>4 else 'both')
