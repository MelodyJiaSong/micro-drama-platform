from leafvoice import *
import time
U=I/'rustle';U.mkdir(exist_ok=True)
phr={'boat':'逍遥老弟，瞧前头！快到了。','watch':'奇怪……怎么总觉得，有什么东西在盯着我？'}
def create(k):
 d=U/k;d.mkdir(exist_ok=True)
 HotspotReviewGate().check(d,'pre_audio')
 model=rd(U/'catalog.json')['default_voice_model']
 assert next(x for x in rd(U/'catalog.json')['models']if x['id']==model)['available']
 p=E/'scenes/s31/groups/g2/资料包'
 row=next(x for x in rd(p/'manifest.json')['refs']if x['kind']=='audio' and x['key'].startswith('c29_' if k=='boat' else 'c1_'))
 voice=R/row['src'];assert sha(voice)==row['sha256']
 if not (d/'ref.json').exists():
  if k=='watch':q=rd(W/'performance/ref.json')
  else:
   resp=invoke('POST /v1/assets',dict(sha256=sha(voice),path=rel(voice),purpose='张四提醒快到岛岸，审看版'),lambda:mc.upload(voice))
   q=dict(id=resp['id'],sha=sha(voice))
  save(d/'ref.json',q)
 ref=rd(d/'ref.json');assert ref['sha']==sha(voice)
 style='渡船快要靠岸，年轻船家在风里扬声招呼同伴，热心，略带一点松了口气的笑意。' if k=='boat'else '年轻男子走在陌生的林子里，突然不安。轻声心里嘀咕，先疑惑，停半拍，后半句声音更低。'
 prompt='音频1仅作音色参考。'+style+'标准普通话，只朗读一次引号内的一句话，纯净单人干声，无配乐、音效、旁白或环境声。台词「'+phr[k]+'」'
 opts={'reference_asset_ids':[ref['id']]}
 rid=audio_request_id(model,prompt,1,opts)
 req=dict(model=model,request_id=rid,options=opts,prompt=prompt,authorization='用户本次要求补入船上快到了、入林察觉注视两段新对白，用于第三集动作预览。')
 if not (d/'request.json').exists():
  save(d/'request.json',req)
  q=invoke('POST /v1/jobs',req,lambda:mc.generate(**req))
 else:
  assert rd(d/'request.json')==req
  q=invoke('GET /v1/jobs',dict(job_id=rid),lambda:mc.request('GET',f'/v1/jobs/{rid}',timeout=50))
 save(d/'last.json',q);print(k,rid,q['state'],len(q.get('artifacts',[])),flush=True)
 if q['state']=='completed'and not(d/'take.json').exists():
  paths=invoke('GET artifacts',dict(job_id=rid,output=rel(d)),lambda:mc.download(rid,d))
  p=next(Path(x)for x in paths if Path(x).suffix.lower()in ['.mp3','.wav','.m4a','.aac'])
  assert p.resolve().is_relative_to(d.resolve())
  save(d/'take.json',dict(src=rel(p),sha=sha(p)))
 return q['state']
if __name__=='__main__':
 if not (U/'catalog.json').exists():save(U/'catalog.json',invoke('models',dict(method='GET',route='/v1/models',purpose='EP03 渡船和草丛两句新声音'),lambda:mc.request('GET','/v1/models',timeout=30)))
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(2)as pool:list(pool.map(create,phr))
