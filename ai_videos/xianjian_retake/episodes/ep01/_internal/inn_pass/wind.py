from common_s import *
place=ep/'cue/_internal/s1_wind';place.mkdir(parents=True,exist_ok=True)
client=MediaClient()
req=place/'request.json';receipt=place/'receipt.json'
title='骤雨'
prompt='纯器乐，古装电影悬疑配乐。低音弦乐急速重复短音，低沉的大鼓和阵阵滚雷般的鼓点交替，起拍直接进入紧张的快节奏，随后越来越密，戛然而止。小调，管弦乐团录音，暗色调。'
authz='用户指出第一场开头配乐过于欢快，换成紧迫的骤雨，沿用要求以媒体服务制作原创配乐并搭配游戏音乐，仅项目内试片。'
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

