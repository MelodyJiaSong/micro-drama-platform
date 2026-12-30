from units import *
import numpy as np
def send(f):
 dest=f.with_suffix('.asr.json')
 if dest.exists():
  assert read(dest)['source_sha256']==sha(f)
 else:
  req=f.with_suffix('.transcribe.json')
  if req.exists():raise RuntimeError("结果待核验，不能重复请求")
  args=['transcribe','--audio',str(f),'--out',str(dest),'--authorization','用户授权第3集荷叶水阵128批出片，核对本批原拍同期对白和成片，禁止补充生成。']
  r=dict(argv=args,source=RequestLog.file(f),target=dest.as_posix())
  write(req,r)
  mc=MediaClient()
  log.invoke('media_generation_service','creation transcribe',r,lambda:mc.provider_cli('creation',args))
 assert dest.exists() and read(dest)['source_sha256']==sha(f)
 return read(dest)['actual_transcription']
def gather(ids,name):
 import soundfile as sf
 def file(k): return Path(cache[k]['path']) if k in cache else W/k/'original.mp4'
 f=W/(name+'.wav');lst=[];spans=[];n=0
 if not f.exists():
  for i in ids:
   k=f'M{i:03}';path=file(k)
   assert k in cache or (W/k/'video.json').exists(),k
   a=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a:0','-ar','24000','-ac','1','-f','s16le','-']),dtype='<i2')
   spans.append(dict(k=k,src=sha(path),start=n/24000,end=(n+len(a))/24000))
   lst+= [a,np.zeros(12000,dtype='<i2')];n+=len(a)+12000
  write(f.with_suffix('.spans.json'),spans)
  sf.write(f,np.concatenate(lst),24000,subtype='PCM_16')
 spans=read(f.with_suffix('.spans.json'));assert [x['k'] for x in spans]==[f'M{i:03}' for i in ids]
 assert all(x['src']==sha(file(x['k']))for x in spans)
 post=send(f);out={}
 for s in spans:
  words=[p for p in post['words']if p['type']=='word'and s['start']-.18<=p['start']<s['end']+.18]
  result=dict(line=''.join(x['text']for x in words),start=round(words[0]['start']-s['start'],3)if words else None,end=round(words[-1]['end']-s['start'],3)if words else None)
  out[s['k']]=result
  if result['line']:print(s['k'],result,flush=True)
 write(f.with_suffix('.lines.json'),out)
if __name__=='__main__':
 if sys.argv[1]=='cut':
  p=W/sys.argv[2];f=p/'hear.wav'
  if not f.exists():sp.run(['ffmpeg','-v','error','-nostdin','-i',p/'cut.mp4','-ar','24000','-ac','1',f],check=True)
  print(send(f)['text'])
 else:gather([int(i) for i in sys.argv[2:]],sys.argv[1])



