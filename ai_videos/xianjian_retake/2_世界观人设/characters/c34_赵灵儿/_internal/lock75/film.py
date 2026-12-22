from common34 import *
from tools.production_checklist import ProductionChecklist
from tools.service_request import RequestLog
from tools.gen_turntable_videos import cli,video_url
from tools.media_client import MediaClient
scope=work/'scope.json'
prompt=work/'turn.txt'
proof=work/'independent.json'
job=work/'job.json'
def verify():
 models=work/'models.json'
 if not models.exists():
  ms=RequestLog(models).invoke('media_generation_service','models',{'path':'/v1/models'},lambda:MediaClient().request('GET','/v1/models'))
  save(models,ms)
 assert 'seedance' in str(read(models)).lower()
 c=ProductionChecklist()
 prior_e=read(prior)
 heard=root/prior_e['review']['path']
 assert prior_e['review']['sha256']==sha(heard)
 assert sha(src)=='f47ff494268ef5164322aa254016bee211a455ec8097e9a0ed8a45c3dd47b873'
 assert read(proof)['approved'] and read(proof)['prompt']==sha(prompt) and read(proof)['input']==sha(src)
 assert '我叫赵灵儿，你呢？' in prompt.read_text(encoding='utf8')
 assert not (chars/'.char_assets.lock').exists()
 save(scope,dict(scope='单人试镜定妆，使用用户指定的 ZL75 素材。没有新的剧集视频。',request='好的用这个来做赵灵儿的人物卡还有视频，只用用它做reference',former='所有有对白的charactor，你都自动让seedance生成几秒的9:16人物视频就好',role='c34',face='ZL75',model='seedance2.5',ratio='9:16',resolution='720p',duration=7,voice='试镜原句，随画面同期发声，无声音参考。',references=[dict(path=rel(src),sha256=sha(src))],prompt=sha(prompt),locked_episode_dialogue=sha(heard),authorized_publication=False))
 for name in ('production_checklist.json','production_checklist.md'):backup(show/name)
 inp=[scope,src,prompt,prior,heard,proof,models]
 if c.load(show).get('inputs',{}).get(rel(scope))!=sha(scope):c.bind(show,[rel(f)for f in inp])
 def mark(k,n,ev,by='Codex · ZL75 试装核对'):
  if c.load(show)['items'][k]['status']=='pending':c.complete(show,k,[rel(f)for f in ev],by,n)
  print(ts(),k,flush=True)
 mark('vision','主动打招呼，观众能感到她对来人的善意与好奇。',[scope,prompt])
 mark('story','在试装棚内与来人问好，再展示侧背服装，没有正片剧情和对切。',[scope,prompt])
 mark('dialogue','仅保留原试镜的一句自我介绍与反问，未改台词。',[prompt,scope])
 mark('audience','独立审看选角照和整条试装稿，可以开拍。复核时关注笑容与侧背停顿。',[prompt,proof],read(proof)['reviewer'])
 mark('truth','选角原照与ZL75指纹相同。白宽袖，珠花双髻。原照未覆盖的裤鞋和背面依文字稿核对。',[src,scope,prompt])
 mark('filming','一镜七秒正面说完、侧停、转到背面。9:16 全身，转身时保持服装一致。',[prompt,scope])
 mark('assets','只上传一张ZL75，服装和表演由文字明确。',[scope,src,prompt])
 mark('audio','已核对既有整集审听回执和文件指纹。独立试装沿用原台词，随视频发声，无声样，正片对白不变。',[prior,heard,scope])
 mark('release','用户指定 ZL75，要求重新生成人物卡和视频。有对白角色竖屏有声试镜，仅七秒单条，720p。',[scope,proof,prompt])
 c.gate(video)
 shutil.copy2(show/'production_checklist.json',work/'audition_ready.json')
 print('ready',flush=True)


def run():
 if video.exists():print('already stored');return
 if not job.exists():
  verify()
  d=dict(started=ts(),status='submitting',req=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(scope)+sha(scope))),prompt=sha(prompt))
  with job.open('x',encoding='utf8')as f:json.dump(d,f)
  args=['multimodal2video','--image',str(src),'--prompt='+prompt.read_text(encoding='utf8').strip(),'--duration=7','--ratio=9:16','--video_resolution=720p','--model_version=seedance2.5','--poll=0']
  r=cli(*args,timeout=600,target=video)or{}
  d.update(sid=r.get('submit_id'),status=r.get('gen_status'),credits=r.get('credit_size'),received=ts());save(job,d);print(d,flush=True)
 d=read(job);assert d.get('sid'),d
 for k in range(100):
  r=cli('query_result','--submit_id='+d['sid'],timeout=150,target=video)or{}
  status=r.get('gen_status');u=video_url(r)
  if status!=d.get('status')or k%6==0:print(ts(),status,str(r.get('queue_info',{}))[:145],flush=True)
  d.update(status=status,checked=ts());save(job,d)
  if status=='success' and u:
   part=work/'turn.part.mp4';RequestLog(video).download('dreamina',u,part,timeout=300,attempt=1)
   st=probe(part);assert any(s['codec_type']=='audio'for s in st)and any(s['codec_type']=='video' and s['height']>s['width'] for s in st)
   part.replace(video);d.update(status='stored',sha=sha(video));save(job,d);print('stored',d,flush=True);return
  if status in ('fail','failed','error'):raise RuntimeError(str(r.get('fail_reason'))[:320])
  time.sleep(18)
if __name__=='__main__':run()


