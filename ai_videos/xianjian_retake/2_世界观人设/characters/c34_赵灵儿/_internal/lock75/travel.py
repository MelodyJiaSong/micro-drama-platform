from supply import *
def travel(j):
 k=f'b{j:02}'
 data=read(w/(k+'_gpt.job.json'))
 audit=(chars/'_internal/request_log.md').read_text(encoding='utf8')
 failures=[json.loads(x)for x in re.findall(r'```json\n(.*?)\n```',audit,re.S)if data['gid'] in x and 'moderated'in x]
 assert len(failures)>0 and 'failed'in str(failures) and not (w/(k+'.png')).exists()
 data.update(status='failed',reason='moderated',receipt=failures[0]['request_id'])
 save(w/(k+'_gpt.job.json'),data)
 direction={15:'余杭去苏州的清晨。左上，木窗旁的中近景，她听见画外朋友的笑话也忍不住笑起来。右上，开阔的余杭木码头，远景，她背着一只小竹篓等船，身后白帆和水鸟，低头看水纹。左下，靠近一步，码头上她听见朋友招呼，转向画面左方，阳光下惊喜的眼神。右下，侧面，她扶着渡船栏杆远望水雾里的江南，江风轻轻拂动浅蓝发带。',21:'苏州白日游记。左上，古代客栈木窗前，女主坐在桌前听见逛街的提议，转头露出雀跃的笑。右上，繁忙的江南街市，拉远看白胡子道士坐在算命摊后，男主和女主站在桌前，低头听他讲。左下，男女二人并肩离开卦摊，回头一笑，远处摊主招手。右下，摄影机穿过围观的人群，在红绸高台下找到女主，她认真抬眼仰望，表情紧张。'}[j]
 prompt='一张由四幅独立的真人古装剧照组成的无字宽幅电影故事板，画面比例16:9，横竖中线将图像精确等分为四格，每一格也是16:9横幅。每格构图、景别与视线都不同，四周无边框，中心无间隔。附图中的成年女演员是本组唯一的女主角，全程沿用她的眉眼鼻唇、双髻白花、蓝飘带、浅蓝滚边的白交领宽袖与长款宝蓝暗花比甲，外景阳光真实。'+('男主是束高马尾、米色布衣和棕色束腰的青年。'if j==21 else '')+direction
 f=w/(k+'_travel.png');job=f.with_suffix('.job.json');log=RequestLog(f)
 opts=dict(model=image_fetch.DEFAULT_MODEL,aspect='16:9',resolution='2K',quality='high')
 if not job.exists():
  info=dict(status='preparing',start=ts(),ref=rel(src),sha256=sha(src),options=opts,authorization=auth,previous=data['gid'],change='新设计的江南旅行分镜',prompt=prompt)
  with job.open('x',encoding='utf8')as a:json.dump(info,a,ensure_ascii=False)
  refs=[]
  def encode():
   refs.append(image_fetch.inline(src));return dict(reference=sha(src),count=len(refs))
  log.invoke('elevenlabs','image_fetch.inline',dict(image=src,authorization=auth),encode)
  info.update(status='submitting');save(job,info)
  gid=log.invoke('elevenlabs','image_fetch.create',dict(**opts,authorization=auth,references=[src],prompt=prompt,previous=data['gid']),lambda:image_fetch.create(image_fetch.api_key(),prompt,refs=refs,target=f,**opts))
  assert gid and isinstance(gid,str)
  info.update(status='submitted',gid=gid,sent=ts());save(job,info);print(ts(),gid,flush=True)
 info=read(job)
 if not f.exists():log.invoke('elevenlabs','image_fetch.wait_download',dict(generation_id=info['gid'],output=rel(f)),lambda:image_fetch.wait_download(image_fetch.api_key(),info['gid'],f))
 with Image.open(f) as im:
  info.update(status='stored',hash=sha(f),dims=im.size,stored=ts());im.verify()
 save(job,info);promote(f,w/(k+'.png'));print(ts(),k,'stored',flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(travel,map(int,sys.argv[1:])))
