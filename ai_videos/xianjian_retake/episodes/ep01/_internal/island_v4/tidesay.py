from islandadr import *
from tideblocks import O
DUB=O/'voice';DUB.mkdir(exist_ok=True)
vwords=['渡口在身后。回来的时候，认准这棵歪脖子树。','海风往外吹……那几片叶子，怎么往林子里跑？','嘘……它也停了。','这东西……会跳！','我连剑法都没学过。再扑过来，我就往边上躲！','还有一只……这么大！','隔这么远，它也打得着我？','藤条甩出来，得收回去……就是现在！']
def new_take():
 HotspotReviewGate().check(DUB,'pre_audio')
 m=rd(Y/'catalog.json')['default_voice_model']
 o=rd(W/'performance/request.json')['options']
 prompt='成年青年男声，按参考音色。登岸后找回去的路，进林被伏击的八句心理活动，每一句都是自己在心里很轻地说给自己听。第一句谨慎记路，第二句疑惑，第三句突然压低，第四句受惊，第五句刚喘过气想好对策，第六七句惊愕，末句等机会然后突然下决心。普通话，灵活自然，保持每秒四至五字。每组引号之间留一秒安静。只读每组引号里的内容。近讲纯干声，无音乐和音效。'+''.join('「'+txt+'」'for txt in vwords)
 rid=audio_request_id(m,prompt,1,o)
 req=dict(model=m,prompt=prompt,request_id=rid,options=o,authorization='用户要求重写登岸观察、听风停步、两次扑击闪避、远程风咒的剧情及动作预演。新编独白对应新走位，非原六句的补发，原任务只查不重提。')
 f=DUB/'request.json'
 if not f.exists():
  save(f,req);q=invoke('POST /v1/jobs',req,lambda:mc.generate(**req))
 else:
  assert rd(f)==req
  q=invoke('GET /v1/jobs',dict(job_id=rid),lambda:mc.request('GET',f'/v1/jobs/{rid}',timeout=55))
 save(DUB/'last.json',q)
 print(rid,q['state'],len(q.get('artifacts',[])),flush=True)
 if q['state']!='completed':return
 if not (DUB/'src.json').exists():
  files=invoke('GET artifacts',dict(job_id=rid,output=rel(DUB)),lambda:mc.download(rid,DUB))
  v=next(Path(x)for x in files if Path(x).suffix.lower() in ('.wav','.mp3','.m4a'))
  save(DUB/'src.json',dict(src=rel(v),sha=sha(v)))
 v=R/rd(DUB/'src.json')['src'];assert sha(v)==rd(DUB/'src.json')['sha']
 dest=DUB/'words.json'
 if not dest.exists() and not (DUB/'asr.json').exists():
  args=['transcribe','--audio',str(v),'--out',str(dest),'--authorization','登岸林战新编心声对齐。']
  save(DUB/'asr.json',dict(argv=args,sha=sha(v)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(v),target=rel(dest)),lambda:mc.provider_cli('creation',args))
 if dest.exists():print(''.join(x['text']for x in rd(dest)['actual_transcription']['words']),flush=True)
if __name__=='__main__':new_take()
