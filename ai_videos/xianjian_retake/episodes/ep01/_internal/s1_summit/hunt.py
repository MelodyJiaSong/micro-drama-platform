from common_s import *
place=ep/'cue/_internal/s1_hunt';place.mkdir(parents=True,exist_ok=True)
client=MediaClient()
req=place/'request.json';receipt=place/'receipt.json'
title='崩云'
prompt='Dark cinematic orchestral action score, percussion-driven high speed aerial chase. Instrumental only. No vocals. Fortissimo from the very first bar. 156 BPM. D minor. Three enormous low war drums, relentless repeated low cello spiccato ostinato in 6/8, contrabasses, militant staccato french horn stabs, huge acoustic orchestra, aggressive Chinese tanggu and sharp pipa tremolo attacks, rolling thunderous drum fills, brass crescendi and silences. Sudden cuts. Imminent danger on a mountain cliff. Ferocious and tense, no lyrical melody, no pop, no synths, no piano, no sentimental violin solos. Thirty second cue for a live action battle.'
authz='用户要求重新制作第一场大气真实的仙侠追击，沿用要求以媒体服务制作原创配乐并搭配游戏音乐，仅项目内试片。'
if not req.exists():
 params=dict(request_id=str(uuid.uuid5(uuid.NAMESPACE_URL,'music/'+rel(place)+'/'+prompt)),model='jimeng_music',prompt=prompt,options={},authorization=authz)
 with req.open('x',encoding='utf8')as f:json.dump(params,f,ensure_ascii=False,indent=2)
 result=invoke('generate music',params,lambda:client.generate(**params))
 save(receipt,result)
if not receipt.exists():raise RuntimeError('查原请求，未重复提交')
jid=read(receipt)['id'];assert jid==read(req)['request_id'];print(stamp(),jid,flush=True)
for i in range(65):
 row=invoke('query music',dict(job_id=jid),lambda:client.request('GET',f'/v1/jobs/{jid}'))
 state=row.get('state',row.get('status'))
 if i==0:print(list(row.keys()))
 print(stamp(),state,flush=True)
 if state in ('failed','cancelled','unknown','rejected'):break
 if state in ('completed','succeeded','success'):
  result=invoke('download music',dict(job_id=jid,target=rel(place)),lambda:client.download(jid,place))
  f=Path(result[0]);assert f.exists() and probe(f)['streams'][0]['codec_name']
  save(place/'job.json',dict(id=jid,state=state,name=title,artifacts=result,file=rel(f),sha256=sha(f),streams=probe(f)['streams']))
  print('ok',f.name,probe(f)['streams']);break
 time.sleep(12)

