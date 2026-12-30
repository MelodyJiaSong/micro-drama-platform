from islandadr import *
BR=I/'broad'
bv=BR/'voice';bv.mkdir(exist_ok=True)
lines=[
'记住这棵老树，回来的时候可别走岔了。',
'怪了，风往海上吹，叶子怎么往林子里跑？',
'怎么没声了？',
'好险！我连一招剑法都没学过……',
'还有一只？',
'这风……是它招来的！',
'婶婶还等着我呢。']
def collect():
 HotspotReviewGate().check(bv,'pre_audio')
 catalog=rd(BR/'catalog.json')
 m=catalog['default_voice_model']
 model=next(x for x in catalog['models'] if x['id']==m and x['available'])
 voice=next(q for q in model['voices'] if q['name']=='飒爽少侠')
 opts={'voice_id':voice['id']}
 text='\n\n'.join(lines)
 rid=audio_request_id(m,text,1,opts)
 req=dict(model=m,request_id=rid,options=opts,prompt=text,authorization='用户要求林战远景版心声有声，并删掉预告闪躲的独白。按新节奏改为七句，使用即梦目录中的青年少侠声作审听临时音轨，非角色资产，不作为正片参考。')
 f=bv/'request.json'
 if not f.exists():
  save(f,req);save(bv/'copy.json',dict(lines=lines,voice=voice))
  q=invoke('POST /v1/jobs',req,lambda:mc.generate(**req))
 else:
  assert rd(f)==req
  q=invoke('GET /v1/jobs',dict(job_id=rid,purpose='收取远景版七句心声'),lambda:mc.request('GET',f'/v1/jobs/{rid}',timeout=60))
 save(bv/'last.json',q)
 print(rid,q['state'],len(q.get('artifacts',[])),flush=True)
 if q['state']!='completed':return q['state']
 if not (bv/'src.json').exists():
  fs0=invoke('GET artifacts',dict(job_id=rid,output=rel(bv)),lambda:mc.download(rid,bv))
  p=next(Path(z)for z in fs0 if Path(z).suffix.lower() in {'.wav','.mp3','.m4a','.aac'})
  assert p.resolve().is_relative_to(bv.resolve())
  save(bv/'src.json',dict(path=rel(p),sha=sha(p)))
 p=R/rd(bv/'src.json')['path'];assert sha(p)==rd(bv/'src.json')['sha']
 dest=bv/'words.json'
 if not dest.exists() and not (bv/'asr.json').exists():
  args=['transcribe','--audio',str(p),'--out',str(dest),'--authorization','核对第三集林战远景版七句新独白、逐句对时。']
  save(bv/'asr.json',dict(args=args,sha=sha(p)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(p),target=rel(dest)),lambda:mc.provider_cli('creation',args))
 if dest.exists():
  print(''.join(x['text']for x in rd(dest)['actual_transcription']['words']),flush=True)
 return q['state']
if __name__=='__main__':
 for i in range(8 if 'poll' in sys.argv else 1):
  if i:time.sleep(22)
  if collect() not in ('queued','running'):break
