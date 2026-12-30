from edition import *
sys.path.insert(0,str(R))
from tools.media_audio import audio_request_id
from tools.service_request import RequestLog
from tools.media_client import MediaClient
C=E/'cue/_internal'
L=C/'v3';L.mkdir(exist_ok=True)
log=RequestLog(L)
client=MediaClient()
def query(path):
 return log.invoke('media_generation_service','GET '+path,dict(purpose='第一集第三版声音制作与复核',path=path),lambda:client.request('GET',path,timeout=65))
catalog=query('/v1/models')
voice=catalog['default_voice_model'];music=catalog['default_music_model']
def definition(m):
 return next(t for t in catalog['models']if t['id']==m and t['available'])
assert voice=='seed_audio_1.5'and music=='jimeng_music'
definition(music)
voices={t['id']:t['name']for t in definition(voice)['voices']}
actors=dict(zip('123456789xy','张十五 郭啸天 杨铁心 曲三 李萍 包惜弱 丘处机 颜烈 段天德 侍卫 店伴'.split()))
roles={v['actor']:v['options']['voice_id']for v in get(C/'v2/roles.json')}
roles.update(侍卫=next(i for i,v in voices.items()if v=='厚实男声'),店伴=next(i for i,v in voices.items()if v=='开朗学长'))
def send(k,prompt,speaker='',m=None,opt=None):
 model=m or voice
 options=opt if opt is not None else dict(voice_id=roles[actors[speaker]]) if speaker else {}
 path=L/k/'request.json';rid=audio_request_id(model,prompt,1,options)
 body=dict(model=model,prompt=prompt,options=options,request_id=rid,authorization='用户明确要求第一集 preview 完整 SeedAudio 配音、音效和电影配乐，已授权音频积分消耗与返修。仅声音。')
 if path.exists():
  assert get(path)==body,k
  return
 dump(path,body)
 try:
  j=log.invoke('media_generation_service','POST /v1/jobs',body,lambda:client.generate(**body))
  assert j['id']==rid
  dump(path.with_name('accepted.json'),dict(id=rid,state=j['state']));print('send',k,j['state'],rid,flush=True)
 except Exception as ex:
  print(k,str(ex)[:380],flush=True);write(path.with_name('issue.txt'),str(ex)[:500]);return
def check(k):
 folder=L/k;path=folder/'request.json';req=get(path);rid=req['request_id']
 if (folder/'actual.json').is_file():return
 j=query('/v1/jobs/'+rid)
 assert j['id']==rid and all(j['request'][v]==req[v]for v in ['prompt','model','options'])
 result=j.get('result')or{}
 status=dict(id=rid,state=j['state'],error=j.get('error'),artifacts=j['artifacts'],provider={k:result.get(k)for k in ['status','history_id','failure','mode','state']})
 dump(folder/'status.json',status);print(k,j['state'],status['provider'],len(j['artifacts']),flush=True)
 if not j['artifacts']:return
 files=log.invoke('media_generation_service','download',dict(id=rid,target=str(folder)),lambda:client.download(rid,folder))
 ans=[]
 for f in files:
  p=Path(f)
  if p.suffix.lower() not in ('.flac','.mp3','.wav','.m4a','.ogg','.aac'):continue
  x=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams'][0]
  sp.run(['ffmpeg','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True)
  sm=sha(p);item=next(a for a in j['artifacts']if a['name']==p.name)
  if item.get('sha256'):assert sm==item['sha256']
  ans.append(dict(sha256=sm,file=rel(p),duration=float(x['duration']),codec=x['codec_name'],sample_rate=x['sample_rate'],channels=x['channels']))
 if ans:dump(folder/'actual.json',ans)
if __name__=='__main__':
 if 'first' in sys.argv:
  send('river','普通话古装广播剧，干净的对白单轨，无音乐，无旁白，无环境音，只说引号中的对白，语速自然，不同句间稍停。一位五十多岁江南说书人，音区中低，声线有沧桑的沙哑，向村口听众缓缓发问：“列位，北边有些村子，你猜怎么认？”顿半拍，自问自答，语气沉下去：“认井。一口井边上，原来总有七八户人家。”停一秒，收起笑意，说得很轻：“井还在。金兵过后，连个打水的人都没剩下。”')
  send('gruel','嫂子，你瞧，它这只翅膀还吊着呢。','6')
  send('ride','踏风。全原创古装电影配乐，器乐合奏，快速行板转快板。低声部皮鼓由远及近，竹梆、弹拨琵琶交错进入，低音弦乐持续断奏，逐步加速，壮阔紧张如群马过桥。中段做一小节骤停，再回到强劲节拍，末段慢慢消散。不含人声。',m=music)
  send('winter','雪夜来客。原创古装悬疑器乐电影配乐，箫的气声与大提琴极弱的持续音为底，泛音和稀疏的冷色金石敲击。小节之间留空，慢慢加深不安。仅乐器，无主唱，无吟唱。',m=music)
  send('yard','炊烟落在晚风里。原创宋代江南田园生活的纯器乐电影配乐。一支竹笛轻轻问，三弦轻巧回应，阮和古琴伴奏。步伐轻快，乡间鸡鸣犬吠的节奏感，旋律有些俏皮，结尾收束在一声余韵上。无任何人声，无现代电子音。',m=music)
 if 'check'in sys.argv:
  for q in sorted(L.glob('*/request.json')):
   try:check(q.parent.name)
   except Exception as e:print(q.parent.name,str(e)[:180])
