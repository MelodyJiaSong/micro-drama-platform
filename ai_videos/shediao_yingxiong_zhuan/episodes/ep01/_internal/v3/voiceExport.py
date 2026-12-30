"""把录音实剪逐句封装成可复用的 48 kHz 24 bit 立体声 WAV，保留已调节的声像与呼吸，关闭场地效果。"""
from sessionH import *
import wave,csv,io,printStudio
def pcm(x):
 frames=np.rint(np.clip(x,-.9999999,.9999998)*8388608).astype('<i4')
 return frames.reshape(-1).view('u1').reshape(-1,4)[:,:3].copy().tobytes()
def decode(buf):
 a=np.frombuffer(buf,dtype='u1').reshape(-1,3).astype('i')
 x=(a[:,2]<<24|a[:,1]<<16|a[:,0]<<8)
 return (x.astype('f')/2**31).reshape(-1,2)
def render(tag,studio):
 path=C/studio;proof=get(C/('mix'+tag)/'binding.json');dest=E/'cue'/('第一集对白')
 assert proof['positions']==sha(path/'review.json') and editorial()==get(path/'projection.json')['changes']
 expected={r['id']:r for r in get(path/'review.json')['takes']};track=np.zeros((T,2),'f')
 out=[];plan=ordering(selections());seen=set();dest.mkdir(parents=True,exist_ok=True)
 def capture(r,x):
  k=r['id'];y=expected[k]
  assert k not in seen
  seen.add(k)
  assert all(json.loads(json.dumps(v))==y[n] for n,v in r.items()),k
  meta=lines[k]
  assert y['samples']==len(x) and .01<getpeak(x)<.999
  p=dest/meta['recordAs']/(f'{sids[meta["sid"]]["n"]:03d}_'+k+'_'+meta['recordAs']+'.wav')
  p.parent.mkdir(parents=True,exist_ok=True)
  b=pcm(x)
  if not p.exists():
   temp=p.with_suffix('.building')
   with wave.open(str(temp),'wb')as w:
    w.setnchannels(2);w.setsampwidth(3);w.setframerate(A);w.writeframes(b)
   temp.rename(p)
  with wave.open(str(p),'rb')as w:
   assert (w.getnframes(),w.getframerate(),w.getnchannels(),w.getsampwidth())==(len(x),A,2,3)
   actual=w.readframes(w.getnframes())
   assert b==actual and not w.readframes(1)
   u=decode(actual);assert getpeak(u-x)<1.4e-7
  a=y['position'];track[a:a+len(u)]+=u
  out.append(dict(id=k,key=meta['key'],role=meta['recordAs'],speaker=meta['speaker'],voice=meta['voiceName'],model='seed_audio_1.5',line=meta['words'],file=rel(p),audio=p.relative_to(E/'cue').as_posix(),sha256=sha(p),at=a,samples=len(u),source=y['input'],take=y['take'],first=y['first_word'],end=y['last_word']))
 printStudio.exporter=capture
 for i in range(1,32):
  ids=[x['id']for x in pl if x['part']==f's{i}']
  if ids:printStudio.group(ids,plan,None)
  print('逐句回读',i,len(out),flush=True)
 out.sort(key=lambda r:r['at']);assert len(out)==len(seen)==len(set(t['sha256']for t in out))==207
 delta=getpeak(track-read_audio(C/('mix'+tag)/'direct.wav'));print('合并差',delta)
 assert delta<5.e-7
 sample=io.StringIO();w=csv.writer(sample,lineterminator='\n')
 w.writerow(['对白','镜头','录音角色','片中称谓','台词','48k起始采样','48k长度','首字秒','末字秒','入选录音','配音模型','音色','文件','SHA-256'])
 for v in out:
  w.writerow([v[n]for n in 'id key role speaker line at samples first end take model voice audio sha256'.split()])
 write(E/'cue'/'第一集对白剪辑表.csv','\ufeff'+sample.getvalue())
 dump(path/'solo.json',dict(stereo=2,rate=A,bits=24,recreated_peak_error=float(delta),master=proof['positions'],program=sha(V/('soundtrack_'+tag+'.m4a')),sources=out))
 print('独立对白',len(out),'录音角色',len(set(x['role']for x in out)),'实选音色',len(set(x['voice']for x in out)))
if __name__=='__main__':render(*sys.argv[1:])
