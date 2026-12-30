from broadvoice import *
L=I/'leaf_pair'
dest=L/'recording';dest.mkdir(exist_ok=True)
phrases=['怪了……前头那几片叶子，怎么逆着风飞？','这、这是什么怪物？','我连一招剑法都没学过……','不管了，拼了！']
utterances=[phrases[0],''.join(phrases[1:])]
def acquire():
 HotspotReviewGate().check(dest,'pre_audio')
 bank=rd(L/'catalog.json');model=bank['default_voice_model']
 assert next(x for x in bank['models'] if x['id']==model)['available']
 ref=rd(W/'performance/ref.json');src=A/'characters/c1_李逍遥/views/c1_李逍遥_audio.mp3'
 assert sha(src)==ref['sha']
 opts={'reference_asset_ids':[ref['id']]}
 prompt='用音频1里年轻男子的音色录两段内心独白。标准普通话，单人近讲，纯净干声，不加配乐、环境声或其他角色。只说引号内的台词。第一段压低声，起初疑惑，最后警觉。第二段起先猛地一惊，问完话停一秒，接下来心里发虚，最后下决心，收住气短促有力。两段之间静默约一秒。第一段「'+utterances[0]+'」第二段「'+utterances[1]+'」'
 rid=audio_request_id(model,prompt,1,opts)
 req=dict(model=model,request_id=rid,options=opts,prompt=prompt,authorization='用户指定第三集林战重写为两处心声，分别点出逆风落叶和初见小怪时的惊慌与决心。沿用李逍遥定稿声样，供有声预演。')
 if not (dest/'request.json').exists():
  save(dest/'request.json',req);save(dest/'script.json',dict(utterances=utterances,ref=rel(src),sha=sha(src)))
  q=invoke('POST /v1/jobs',req,lambda:mc.generate(**req))
 else:
  assert req==rd(dest/'request.json')
  q=invoke('GET /v1/jobs',dict(job_id=rid,purpose='查询两处心声，保持原单'),lambda:mc.request('GET',f'/v1/jobs/{rid}',timeout=50))
 save(dest/'last.json',q)
 print(rid,q['state'],len(q.get('artifacts',[])),flush=True)
 if q['state']!='completed':return q['state']
 if not (dest/'take.json').exists():
  paths=invoke('GET artifacts',dict(job_id=rid,output=rel(dest)),lambda:mc.download(rid,dest))
  p=next(Path(v)for v in paths if Path(v).suffix.lower() in ('.wav','.m4a','.mp3','.aac'))
  assert p.resolve().is_relative_to(dest.resolve())
  save(dest/'take.json',dict(src=rel(p),sha=sha(p)))
 p=R/rd(dest/'take.json')['src']
 assert sha(p)==rd(dest/'take.json')['sha']
 f=dest/'words.json'
 if not f.exists()and not (dest/'asr.json').exists():
  args=['transcribe','--audio',str(p),'--out',str(f),'--authorization','第三集林战两处心声听审和分句对时']
  save(dest/'asr.json',dict(args=args,sha=sha(p)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(p),target=rel(f)),lambda:mc.provider_cli('creation',args))
 if f.exists():print(''.join(w['text']for w in rd(f)['actual_transcription']['words']))
 return q['state']
if __name__=='__main__':acquire()

