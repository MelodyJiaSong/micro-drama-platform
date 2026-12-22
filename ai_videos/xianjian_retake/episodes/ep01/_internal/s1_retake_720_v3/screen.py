from common_s import *
import numpy as np,cv2, math
from concurrent.futures import ThreadPoolExecutor
def clip(n):
    d=read(work/'ledger'/('ep1_s1_'+n+'.json'));return root/d['path']
def ffcmd(*args):
    return subprocess.check_output([str(a) for a in ['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','3',*args]],cwd=root)
def sheet(path,name,rate=1,start=0,seconds=None,w=254,cols=4):
    dur=next(float(t['duration']) for t in probe(path)['streams'] if t.get('width'))
    end=min(start+seconds,dur) if seconds else dur
    count=math.ceil((end-start)*rate)
    rows=math.ceil(count/cols)
    target=work/'screen'/(name+'.jpg')
    target.parent.mkdir(exist_ok=True)
    filt=f"fps={rate}:round=up,scale={w}:-2,drawtext=fontfile='C\\:/Windows/Fonts/consola.ttf':text='%{{pts\\:flt\\:{start}}}':fontsize=13:fontcolor=white:box=1:boxcolor=black@0.64:x=4:y=h-18,tile={cols}x{rows}"
    ffcmd('-y','-ss',start,'-t',end-start,'-i',path,'-vf',filt,'-frames:v',1,'-q:v',3,target)
def analyze(key):
    path=clip(key)
    sheet(path,key,1,cols=5,w=248)
    pixels=np.frombuffer(ffcmd('-i',path,'-an','-vf','fps=24,scale=160:90:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'),np.uint8).reshape(-1,90,160,3).astype('float32')
    y=pixels[:,:,:,0]*.114+pixels[:,:,:,1]*.587+pixels[:,:,:,2]*.299
    dd=abs(np.diff(y,axis=0)).mean(axis=(1,2))
    cuts=[i+1 for i,d in enumerate(dd) if d>=14 and d>2.35*(np.median(dd[max(0,i-4):i+5])+.15)]
    info=dict(duration=len(y)/24,moves=[round(i/24,3) for i in cuts],cuts=[],diff=np.round(dd,3).tolist())
    for m,n in zip([0]+cuts,cuts+[len(y)]):
        rg=pixels[m:n,10:80:4,::6]
        info['cuts'].append([round(m/24,2),round(n/24,2),np.percentile(y[m:n,10:80:3,::4],[4,50,96]).round(1).tolist(),rg.mean(axis=(0,1,2))[::-1].round(1).tolist()])
    aud=ffcmd('-i',path,'-vn','-ar','16000','-ac','1','-f','f32le','-')
    a=np.frombuffer(aud,np.float32)
    rms=20*np.log10(np.sqrt(np.mean(a[:len(a)//1600*1600].reshape(-1,1600)**2,axis=1))+1e-6)
    info.update(audioPeak=float(abs(a).max()),audioDB=np.round(rms,1).tolist(),file=rel(path))
    save(work/'screen'/(key+'.json'),info)
    print(key,'cuts',info['moves'],'audio',np.percentile(rms,[20,65,95]).round(1),flush=True)
def transcript(key,f):
    d=work/'transcripts';d.mkdir(exist_ok=True)
    target=d/(key+'.json')
    source=d/(key+'.wav')
    if not target.exists():
        if not source.exists():ffcmd('-y','-i',f,'-vn','-ar','24000','-ac',1,'-c:a','pcm_s16le',source)
        request=d/(key+'.start.json')
        params=['transcribe','--audio',str(source),'--out',str(target),'--authorization','用户已授权第一场正式制作，核对正式条原声台词及制作字幕。']
        with request.open('x',encoding='utf8')as fp:json.dump(dict(audio=rel(source),hash=sha(source),target=rel(target),at=stamp()),fp)
        invoke('creation transcribe',dict(argv=params,source=RequestLog.file(source),target=rel(target)),lambda:MediaClient().provider_cli('creation',params))
    payload=read(target)
    assert payload.get('http_status')==200 and payload['source_sha256']==sha(source)
    return payload['actual_transcription']
def one(k):
    if not (work/'screen'/(k+'.json')).exists():analyze(k)
    if k not in ['g1','g2']:
        print(k,transcript(k,clip(k))['text'],flush=True)
if __name__=='__main__':
    args=sys.argv[1:]
    if args and args[0]=='zoom':
        _,key,first,length,rate,label=args
        sheet(clip(key),label,float(rate),float(first),float(length),308,4)
    elif args and args[0]=='watch':
        inqueue=set(['g'+str(n) for n in range(1,9)])
        futs=[]
        with ThreadPoolExecutor(max_workers=2) as pool:
            for tick in range(150):
                for k in list(inqueue):
                    ledger=work/'ledger'/('ep1_s1_'+k+'.json')
                    if not ledger.exists():continue
                    try:row=read(ledger)
                    except Exception:continue
                    if row['status'] in ['stored','failed']:
                        inqueue.remove(k)
                        if row['status']=='stored':futs.append(pool.submit(one,k))
                if not inqueue:break
                time.sleep(6)
            for fut in futs:fut.result()
    else:
        for n in args:one(n)
