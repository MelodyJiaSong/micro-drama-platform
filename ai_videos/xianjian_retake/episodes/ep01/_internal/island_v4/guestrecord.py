from rimvoice import *
from concurrent.futures import ThreadPoolExecutor
orders={'c4':[58,62,66,68,70],'c5':[57,63,69]}
def collect(k):
 d=G/k;d.mkdir(exist_ok=True)
 HotspotReviewGate().check(d,'pre_audio')
 z=rd(G/'catalog.json');model=z['default_voice_model']
 assert any(x['id']==model and x['available'] for x in z['models'])
 def ref(s):
  return next(x for x in rd(E/f'scenes/s{s}/groups/g1/资料包/manifest.json')['refs']if x['key'].startswith(k+'_') and x['kind']=='audio')
 x=ref(4);src=R/x['src'];assert sha(src)==x['sha256']==ref(5)['sha256']
 if not(d/'ref.json').exists():
  if (d/'upload.json').exists():raise ValueError('查原上传')
  save(d/'upload.json',dict(src=rel(src),sha=sha(src)))
  q=invoke('POST /v1/assets',dict(file=RequestLog.file(src),purpose='第一集随从对白按角色固定音色，同一人一次录完'),lambda:mc.upload(src))
  save(d/'ref.json',dict(src=rel(src),id=q['id'],sha=sha(src)))
 rf=rd(d/'ref.json');assert rf['sha']==sha(src)
 cuts=[[j,*lines[j-1]]for j in orders[k]]
 text='  '.join('「'+v[-1]+'」'for v in cuts)
 opts={'reference_asset_ids':[rf['id']]}
 how='嗓音厚实，前两句饥饿催促，中间嫌酒淡，拒绝换酒，最后咬过一口鸡肉低声赞许。' if k=='c4' else '第一句放松，第二句尝了口酒，奇怪地抱怨，第三句拿到饭菜松口气。'
 prompt='以音频1里男子的原声表演。一个成年男子，自始至终保持同一个人的音色、音区、读音习惯和年龄。自然普通话，室内对话，语速中等略快。近讲干声，不加混响、音乐、环境或音效。'+how+'只念各对引号里的台词一次，各句之间留半秒钟静默，不念标点和说明。'+text
 rid=audio_request_id(model,prompt,1,opts)
 req=dict(model=model,request_id=rid,options=opts,prompt=prompt,authorization='用户要求第一集两名随从声音一致，按当前人物卡固定音色，各自一次录齐本人全部台词，供原片换声审看。')
 if not (d/'request.json').exists():
  save(d/'request.json',req);save(d/'takes.json',cuts)
  q=invoke('POST /v1/jobs',req,lambda:mc.generate(**req))
 else:
  assert req==rd(d/'request.json')
  q=invoke('GET /v1/jobs',dict(job_id=rid,purpose='查询原单'),lambda:mc.request('GET',f'/v1/jobs/{rid}',timeout=48))
 save(d/'last.json',q);print(k,rid,q['state'],len(q.get('artifacts',[])),flush=True)
 if q['state']!='completed':return
 if not (d/'take.json').exists():
  paths=invoke('GET artifacts',dict(job_id=rid,output=rel(d)),lambda:mc.download(rid,d))
  path=next(Path(y)for y in paths if Path(y).suffix.lower()in ['.mp3','.wav','.m4a','.aac'])
  assert path.resolve().is_relative_to(d.resolve());save(d/'take.json',dict(src=rel(path),sha=sha(path)))
 path=R/rd(d/'take.json')['src']
 f=d/'words.json'
 if not f.exists()and not (d/'asr.json').exists():
  args=['transcribe','--audio',str(path),'--out',str(f),'--authorization','第一集随从声线核对与对时']
  save(d/'asr.json',dict(args=args,sha=sha(path)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(path),target=rel(f)),lambda:mc.provider_cli('creation',args))
 if f.exists():print(k,rd(f)['actual_transcription'].get('text','')[:135])
if __name__=='__main__':
 with ThreadPoolExecutor(2)as pool:list(pool.map(collect,orders))
