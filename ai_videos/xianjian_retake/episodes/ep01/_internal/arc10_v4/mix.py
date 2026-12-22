from supply import *
from gallery import board,rel
import numpy as np
S=48000
def pcm(f,stereo=False):
 val=subprocess.check_output(['ffmpeg','-loglevel','error','-i',f,'-vn','-ac',str(2 if stereo else 1),'-ar',str(S),'-f','f32le','pipe:1'])
 return np.frombuffer(val,dtype='<f4').reshape(-1,2) if stereo else np.frombuffer(val,dtype='<f4')
def db(a):return float(20*np.log10(max(a,.00000001)))
def level(a):
 step=S//100
 return (np.mean(a[:len(a)//step*step].reshape(-1,step)**2,axis=1)+1e-12)**.5
def voice(arg):
 k,r=arg;f=take(k);a=pcm(f)
 if f.name=='sample.wav':
  words=read(w/f'listen/actor{cases[k][0]}.json')['words']
  a=a[:round((max(v['end']for v in words if v['text'].strip())+.22)*S)]
  a=a.copy();a[-4320:]*=np.linspace(1,0,4320)
 lv=level(a)
 peak=np.quantile(lv,.96)
 assert db(peak)>-51,(k,db(peak))
 active=np.where(lv>max(.00015,peak*.033))[0]
 first=max(0,(active[0]-9)*480);last=(active[-1]+14)*480
 b=a[first:last].copy()
 target=r['end']-r['t']
 speed=max(1,len(b)/S/(target-.035))
 if speed>1:
  raw=subprocess.run(['ffmpeg','-loglevel','error','-f','f32le','-ar','48000','-ac','1','-i','pipe:0','-af',f'atempo={speed*1.012:.5f}','-f','f32le','pipe:1'],input=b.tobytes(),stdout=subprocess.PIPE,check=True).stdout
  b=np.frombuffer(raw,dtype='<f4').copy()
 end=round(target*S)
 if len(b)>end:
  b=b[:end]
 lv=level(b)
 b*=10**((-16-db(np.quantile(lv,.89)))/20)
 b=np.tanh(b*.99).astype(np.float32)
 fade=min(390,len(b)//3);b[:fade]*=np.linspace(0,1,fade);b[-fade:]*=np.linspace(1,0,fade)
 return k,r,b,dict(path=rel(f),sha=sha(f),speed=round(speed,3),seconds=len(b)/S,loudness=round(db(np.quantile(level(b),.9)),2))
def mix(n):
 old=read(p/f'ep{n:02}_arc_v3/audio_preview.json')
 dest=board(n)/'_internal/review.m4a'
 dest.parent.mkdir(exist_ok=True,parents=True)
 todo=[(k,r) for k,g,i,j,r,line in cueinfo(n) if k in cases]
 missing=[k for k,r in todo if not take(k)]
 if missing:print('pending',n,len(missing),missing[:5],flush=True);return
 report=w/f'mix{n}.json'
 base=root/old['audio']
 if report.exists() and dest.exists():
  q=read(report)
  if all(sha(take(k))==q['takes'][k]['sha']for k,r in todo) and sha(base)==q['input'] and sha(dest)==q['output'] and (n<9 or q.get('sample_ends')):return
 records={}
 if not todo:shutil.copyfile(base,dest)
 else:
  count=round(old['duration']*S)
  music=pcm(base,True)[:count].copy()
  if len(music)<count:music=np.pad(music,((0,count-len(music)),(0,0)))
  duck=np.ones(count,dtype=np.float32)
  main=np.zeros(count,dtype=np.float32)
  with ThreadPoolExecutor(4)as pool:
   for k,r,b,meta in pool.map(voice,todo):
    t=round(r['t']*S);end=t+len(b)
    assert not np.any(main[t:end]),(k,t)
    main[t:end]=b
    bg=db(np.quantile(level(music[t:end].mean(axis=1)),.90))
    gain=min(0,-30-bg)
    vol=10**(gain/20)
    a=max(0,t-int(.20*S));c=min(count,end+int(.5*S))
    curve=np.interp(np.arange(c-a),[0,t-a,end-a,c-a],[1,vol,vol,1])
    duck[a:c]=np.minimum(duck[a:c],curve)
    records[k]=dict(meta,start=t/S,end=end/S,bg_db=round(bg+gain,1))
  music*=duck[:,None];music+=main[:,None]
  proc=subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-af','alimiter=limit=0.88:level=false:latency=1','-c:a','aac','-b:a','224k','-movflags','+faststart',dest],input=music.tobytes(),check=True)
 save(report,dict(input=sha(base),output=sha(dest),takes=records,sample_ends=True))
 print(n,'mixed',len(records),[(k,v['speed'])for k,v in records.items()if v['speed']>1.28],flush=True)
def check(n):
 f=board(n)/'_internal/review.m4a'
 if not f.exists():return
 meta=read(w/f'mix{n}.json')
 assert sha(f)==meta['output']
 base=read(p/f'ep{n:02}_arc_v3/audio_preview.json')
 if n in [1,3]:
  assert sha(f)==sha(root/base['audio'])
  tr=transcribe(f,f'v3_{n}_{sha(f)[:10]}')
 else:tr=transcribe(f,f'mix_{n}_{sha(f)[:10]}')
 assert tr
 rows=[]
 for k,g,i,j,r,line in cueinfo(n):
  if not i:continue
  ref=meta['takes'].get(k,r)
  start=ref.get('start',r['t'])
  words=[q for q in tr['words'] if start-.15<=(q['start']+q['end'])/2<ref['end']+.22]
  heard=''.join(q['text']for q in words).strip()
  v=round(SequenceMatcher(None,hz(line),hz(heard),autojunk=False).ratio(),3)
  rows.append([k,i,line,heard,v])
 save(w/f'compare{n}.json',dict(sha=sha(f),lines=rows))
 print(n,len(rows),[r for r in rows if r[-1]<.65][:9],flush=True)
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):
  mix(n);check(n)
