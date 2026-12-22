from common48 import *
from tools.production_checklist import ProductionChecklist
from tools.service_request import RequestLog
from tools.gen_turntable_videos import cli,video_url
proof=work/'audience.json'
prompt=work/'prompts/turn.txt'
sound=li/'views/c1_李逍遥_audio.mp3'
scope=work/'scope.json'
job=work/'job.json'
def verify():
 c=ProductionChecklist()
 prior_e=read(prior)
 heard=root/prior_e['review']['path']
 assert prior_e['review']['sha256']==sha(heard)
 assert prior_e['voice_samples']['1']['sha256']==sha(sound)
 assert sha(src)==next(a['sha256']for a in read(src.parent/'_internal/index.json')['roles'][0]['options']if a['code']=='X48')
 assert sha(src)=='6e88e009faef0214161041c24a75430355efa3677afc8af2b1e11080cf845e31'
 assert read(proof)['prompt']==sha(prompt)and read(proof)['input']==sha(src)
 assert card(read(cc))['audition']['text'] in prompt.read_text(encoding='utf8')
 assert not (chars/'.char_assets.lock').exists()
 save(scope,dict(scope='角色试镜，单人一镜到底。只授权此素材。没有新的剧集镜头。',request='选择X48吧，重出人物卡，视频，还有故事版相关的图片',former='所有有对白的charactor，你都自动让seedance生成几秒的9:16人物视频就好',role='c1',face='X48',model='seedance2.5',ratio='9:16',resolution='720p',duration=7,voice='原有试镜原声主样和原句均沿用。没有要求角色换声。',references=[dict(path=rel(f),sha256=sha(f))for f in(src,portrait,sound)],prompt=sha(prompt),locked_episode_dialogue=sha(heard),authorized_publication=False))
 for name in ('production_checklist.json','production_checklist.md'):backup(show/name)
 inp=[scope,src,portrait,sound,prompt,prior,heard,proof,work/'models.json']
 current=c.load(show)
 if current.get('inputs',{}).get(rel(scope))!=sha(scope):
  c.bind(show,[rel(f)for f in inp])
 def mark(k,n,ev,by='Codex · X48 单人试镜核对'):
  if c.load(show)['items'][k]['status']=='pending':c.complete(show,k,[rel(f)for f in ev],by,n)
  print(ts(),k,flush=True)
 mark('vision','伙计拿家常饭跟婶婶打趣，笑时能看见亲近和机灵。',[scope,prompt])
 mark('story','只有朝镜头答一句再侧身、背身的单人定装表演。无新剧情，无其他人物和对切。',[scope,prompt])
 mark('dialogue','使用已有人物试镜同一句简体中文对白。开口先喊婶婶，再拿吃饭说事，余下只留转身和衣料声。',[prompt,sound,scope])
 mark('audience','独立观众已看本次试镜完整内容。只覆盖本条角色试镜，原文与风险见证据。',[prompt,proof],'独立观众 · Codex 试镜审看原文')
 mark('truth','按已选 X48 照核对发带、眉眼、麻衣层次。只交付真人演员试装，未搬用片段或游戏画面。',[src,portrait,scope])
 mark('filming','9:16 固定机位全身。正面说话后转向画面左边，再到背面，保持脚底和头顶完整。',[prompt,portrait])
 mark('assets','图1为本轮选角照，图2为同演员棚内全身照。声音只用原角色主样，校验与已确认来源一致。',[scope,prior,src,portrait,sound])
 mark('audio','整集听审确认及原声指纹已核，本条沿用原试镜对白与声样。整集对白与时间均未修改，不把本条新增表演视作已通过听审。',[prior,heard,sound,scope],'用户既有听审，Codex 核对原件')
 mark('release','本次用户指定 X48 并要求重出人物卡、视频和故事板图。沿用其对有对白角色的竖屏 Seedance 试镜指示，仅一条，720p、7秒为本次制作选定。',[scope,proof,prompt],'用户指定范围，Codex 核对')
 c.gate(video)
 shutil.copy2(show/'production_checklist.json',work/'audition_ready.json')
 print('ready',flush=True)
def run():
 if video.exists():print('already stored');return
 if not job.exists():
  verify()
  d=dict(started=ts(),status='submitting',req=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(scope)+sha(scope))),prompt=sha(prompt))
  with job.open('x',encoding='utf8')as f:json.dump(d,f)
  args=['multimodal2video','--image',str(src),'--image',str(portrait),'--audio',str(sound),'--prompt='+prompt.read_text(encoding='utf8').strip(),'--duration=7','--ratio=9:16','--video_resolution=720p','--model_version=seedance2.5','--poll=0']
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

