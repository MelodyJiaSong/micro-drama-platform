from common_s import *
place=ep/'cue/_internal/s1_summit';place.mkdir(parents=True,exist_ok=True)
client=MediaClient()
req=place/'request.json';receipt=place/'receipt.json'
title='两崖之间'
prompt='原创中国仙侠电影动作配乐《两崖之间》，纯器乐连续五十秒，绝无人声、念白、歌词、齐唱和哼唱。真实交响乐团和中国民族乐器同处大录音厅，空间开阔，松弛而有力量。第一拍就是飞剑踏出悬崖的急促低弦与三声拨弦，随即宽阔的长笛、竹笛与圆号拉开一支悠长又意气风发的五声旋律，在高山峡谷的空气里飞翔。中段约十三秒起，低音弦乐轮奏突然追近，大堂鼓、低铜管和急促琵琶轮指一问一答，两次从左后逼近的危机，第二次更猛。约二十八秒时忽然撤去打击乐和高频，只留两声带悬念的低弦，仿佛坠入湿冷山洞，尾音渐渐散去。宽广、克制、富有动态，不要游戏循环音乐、流行歌曲、电子节拍、冲击波音效、机械鼓点或持续满奏。'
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

