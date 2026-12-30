from pathlib import Path
import json,hashlib,sys,time,subprocess,csv,math,gc,statistics,datetime
from PIL import Image, ImageDraw, ImageChops
R=Path(__file__).resolve().parent
W=R.parents[1]; C=W.parents[1]
sys.path.insert(0,str(W))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def emit(path,info):
    with path.open('x',encoding='utf8') as f:json.dump(info,f,ensure_ascii=False,indent=2)
def layout(imgs,nx,w,h,p):
    im=Image.new('RGB',(w*nx,(h+18)*math.ceil(len(imgs)/nx)),(20,29,39))
    draw=ImageDraw.Draw(im)
    for j,(tag,img) in enumerate(imgs):
        x,y=(j%nx)*w,(j//nx)*(h+18)
        thumb=img.copy()
        thumb.thumbnail((w,h),Image.Resampling.LANCZOS)
        im.paste(thumb,(x+(w-thumb.width)//2,y+(h-thumb.height)//2))
        draw.text((x+4,y+h+1),tag,fill=(237,242,250))
    im.save(p,quality=94,subsampling=0)
    print(p.name,flush=True)
def play(path,wh,n=None):
    w,h=wh
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-threads','1','-show_entries','stream=codec_type,codec_name,avg_frame_rate,width,height,duration,nb_frames:frame=best_effort_timestamp_time','-of','json',str(path)]))
    meta=info['streams']
    assert len(meta)==1 and meta[0]['codec_type']=='video'
    pts=[round(1e6*float(t['best_effort_timestamp_time'])) for t in info['frames']]
    if n: assert pts==[i*20000 for i in range(n)] and meta[0]['avg_frame_rate']=='50/1' and (meta[0]['width'],meta[0]['height'])==(1920,1080)
    else: n=len(pts)
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-threads','2','-re','-i',str(path),'-an','-filter_threads','1','-vf',f'scale={w}:{h}:flags=area,format=rgb24','-fps_mode','passthrough','-threads','1','-f','rawvideo','pipe:1']
    t0=time.perf_counter();proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    times=[];frames=[];hashes=[];mx=0
    while True:
        data=proc.stdout.read(w*h*3)
        if len(data)==0:break
        assert len(data)==w*h*3
        times.append(round(time.perf_counter()-t0,6))
        hashes.append(hashlib.sha256(data).hexdigest())
        im=Image.frombytes('RGB',(w,h),data)
        a,b,c=im.split()
        mx=max(mx,ImageChops.difference(a,b).getextrema()[1],ImageChops.difference(b,c).getextrema()[1],ImageChops.difference(a,c).getextrema()[1])
        frames.append(im)
    end=proc.wait();err=proc.stderr.read().decode('utf8','replace')
    assert end==0 and len(frames)==n,(path,end,len(frames),n,err)
    d=dict(file=path.name,sha256=digest(path),meta=meta[0],pts_us=pts,times_s=times,pid=proc.pid,rc=end,wall_s=round(time.perf_counter()-t0,4),pixel_chroma_max=mx,scale=wh,unique_frames=len(set(hashes)),rgb_sha256=hashes,command=cmd)
    print(path.name,proc.pid,n,round(d['wall_s'],2),'s',mx,flush=True)
    return d,frames
def buffered(pair,times):
    small=[[im.resize((320,180),Image.Resampling.BILINEAR) for im in f] for f in pair]
    fr=[]
    for a,b in zip(*small):
        im=Image.new('RGB',(640,180));im.paste(a,(0,0));im.paste(b,(320,0));fr.append(im)
    logs=[];n=len(fr)
    for rate in (1,.25):
        frameclock=[]
        t0=time.perf_counter()
        for index,im in enumerate(fr):
            deadline=t0+times[index]*1e-6/rate
            delay=deadline-time.perf_counter()
            if delay>0:time.sleep(delay)
            surface=im.copy();px=surface.getpixel((160,90))
            frameclock.append(round(time.perf_counter()-t0,6))
        seconds=n/50/rate
        time.sleep(max(0,t0+seconds-time.perf_counter()))
        errs=[abs(frameclock[i]-times[i]*1e-6/rate) for i in range(n)]
        logs.append(dict(rate=rate,n=n,times_s=frameclock,expected_s=seconds,actual_s=round(time.perf_counter()-t0,6),max_error_ms=round(1000*max(errs),2)))
    return logs,fr
samples={2004:[0,16,23,26,31,39,47,55,57,60,63,70,74,80,88,96],2006:[0,13,23,26,32,35,39,42,45,48,51,54,58,62,66,81],2007:[0,10,20,28,34,39,43,48,54,58,62,65,71,76,80,81]}
detail={2004:[51,54,55,56,57,58,59,60,61,62,63,64,67,70,75,80,88,96],2006:[21,23,26,29,32,35,38,40,42,44,45,48,51,52,53,55,58,65],2007:[43,48,51,54,56,58,60,62,64,66,68,70,72,74,76,78,80,81]}
crop={2004:(194,235,676,540),2006:(291,146,816,499),2007:(348,151,625,394)}
for k in (2004,2006,2007):
    u=R/f'k{k}_support05'; action=next((C/'actions').glob(f'k{k}_*'))
    b=action/'Unity/support05';n=97 if k==2004 else 82
    if (u/'playback.json').is_file():continue
    sums=[line.split('  ',1) for line in (b/'SHA256SUMS').read_text('utf8').splitlines()]
    for sha,f in sums: assert digest(b/f)==sha,f
    assert digest(b/'White.tsv')==digest(b/'Composite.tsv')
    ref=next((action/'ref').glob('*128_c.mp4'))
    take=W/'takes'/ref.stem
    baselines=json.loads((u/'baseline.json').read_text('utf8'))['takes']
    base=next(iter(baselines.values()))
    verified={}
    for z in ('frames.dat','events.tsv','inputs.txt','1.rpg'):
        observed=digest(take/z)
        assert observed==base[z],z
        verified[z]=observed
    cap=json.loads((take/'capture.json').read_text('utf8'))
    r,frames=play(ref,(320,200))
    ix=sorted(set(round(j*(len(frames)-1)/11) for j in range(12)))
    layout([(f'j{i}  {r["pts_us"][i]/1e6:.3f}s',frames[i]) for i in ix],3,320,200,u/'replay.jpg')
    del frames
    print('proof',list(cap.keys()),flush=True)
    rec=dict(k=k,ref=r,raw=verified,capture=cap,source=ref.stem,manifest=digest(b/'SHA256SUMS'),zip=digest(b/f'k{k}_support05_Unity.zip'),sync=digest(b/'White.tsv'),count=len(sums),clips=[])
    pair=[]
    for layer in ('Composite','White'):
        info,frames=play(b/f'k{k}_Wide_{layer}.mp4',(960,540),n)
        rec['clips'].append(info)
        pair.append(frames)
    assert rec['clips'][1]['pixel_chroma_max']<=3
    rec['clock'],fr=buffered(pair,rec['clips'][0]['pts_us'])
    layout([(f'U{i}  {i/50:.2f}s',fr[i]) for i in samples[k]],2,640,180,u/'clock.jpg')
    for layer,ff in zip(('color','white'),pair):
        layout([(f'U{i}',ff[i].crop(crop[k])) for i in detail[k]],3,415 if k!=2007 else 277,256 if k!=2007 else 243,u/(layer+'.jpg'))
    del pair,ff,fr,frames
    emit(u/'playback.json',rec)
    gc.collect();print('done',k,flush=True)
