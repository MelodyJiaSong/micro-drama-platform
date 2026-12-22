from screen import *
from tools.production_checklist import ProductionChecklist
from tools import gen_turntable_videos as gt
import contextlib
ledger_lock=threading.Lock()
def check(i):
 f=screen/f'c{i}.json';a=read(f)
 audit=screen/f'independent_{i}.json'
 r=read(audit)
 assert r['passed'] and r['source']==sha(f) and r['id']==i
 assert sha(root/a['source'])==a['sha'] and sha(root/a['views'])==a['sheet']
 return [f,audit,root/a['source'],root/a['views']]
@contextlib.contextmanager
def gate(ids):
 checks=[x for i in ids for x in check(i)]
 path=screen/('batch_'+str(ids[0])+'_'+str(ids[-1]))
 path.mkdir(exist_ok=True)
 scoped=path/'scope.json'
 save(scoped,dict(actors=ids,request='确保每个有台词的人物，都有人物完整视图还有seedance人物video',scope='只做这些角色的单人转身试镜和一句原声样本，角色资产用途。每人一次，Seedance 2.5 720p 9:16 5秒。禁止剧集出片。',source='xianjian_yi 022'))
 inputs=[scoped,*checks];c=ProductionChecklist()
 backup={k:(d/k).read_bytes()for k in ('production_checklist.json','production_checklist.md')}
 for k,v in backup.items():(path/('previous_'+k)).write_bytes(v)
 notes=dict(vision='让观众看到这个人怎样站立、怎样开口，区分同场人物。只审单人定妆。',story='每人一句与其场景相符的试镜台词，原地先说后转，不承接剧集情节。',dialogue='逐人核对台词身份和时长，长句已节选为独立短句。',audience='逐人冷读及图像由独立观众签署，仅提交本次复核通过者。',truth='试镜使用当前造型图和角色身份，参照分镜中本人台词。',filming='固定全身竖构图，正面开口，侧面转至背面，无切镜。',assets='检查正面、侧面和背面造型以及当前图指纹。各人单独提交本剧正脸全身参考。',audio='本批为独立采声的单人试镜，用户已要求每位台词人物有专属角色视频，不生成整集视频。整集听审仍待用户验收。',release='用户明确要求给每个台词人物补全 Seedance 人物视频。按本剧单人试镜参数，仅补缺项，剧集出片未授权。')
 print('binding',ids,flush=True)
 c.bind(d,[str(x)for x in inputs])
 try:
  for k,v in notes.items():
   c.complete(d,k,[str(scoped)]+[str(x) for x in checks if x.name.startswith('independent_')], 'Codex 独立试镜审阅记录核对' if k=='audience' else 'Codex 单人试镜',v)
  c.gate(d)
  for k in backup:shutil.copyfile(d/k,path/k)
  print('bound',flush=True)
  yield
 finally:
  current=read(d/'production_checklist.json')
  if scoped.relative_to(root).as_posix() in current['inputs']:
   for k,v in backup.items():(d/k).write_bytes(v)
def request(i):
 info=read(screen/f'c{i}.json')
 c=actor(i)
 f=screen/f'receipt{i}.json';ticket=screen/f'ticket{i}.json'
 assert not (c/(c.name+'_turntable.mp4')).exists()
 if ticket.exists():return
 check(i)
 args=['multimodal2video','--image',str(root/info['source']),'--prompt='+info['prompt'],'--duration=5','--ratio=9:16','--video_resolution=720p','--model_version=seedance2.5','--poll=0']
 with ticket.open('x',encoding='utf8')as o:json.dump(dict(info=sha(screen/f'c{i}.json'),at=time.time()),o)
 s=gt.cli(*args,timeout=600,target=c)or {}
 sid=s.get('submit_id')
 if not sid:
  save(f,dict(state=s.get('gen_status'),error=str(s.get('fail_reason')or s.get('errmsg')or s.get('message')or '')[:300],keys=list(s.keys())))
  print(i,'no receipt',read(f),flush=True)
  return
 save(f,dict(sid=sid,state=s.get('gen_status')))
 with ledger_lock:gt.ledger(chars,sid,c.name)
 q=fetch(i)
 print(i,str(q)[:210],flush=True)
def fetch(i):
 c=actor(i);stem=c.name+'_turntable';f=screen/f'receipt{i}.json'
 x=read(f);sid=x.get('sid')
 if not sid or x.get('done'):return x
 a=gt.cli('query_result','--submit_id='+sid,timeout=120,target=c) or {}
 x.update(state=a.get('gen_status'),queue=a.get('queue_info'),error=str(a.get('fail_reason',''))[:140])
 if x['state']=='success' and gt.video_url(a):
  dst=c/(stem+'.mp4')
  if not dst.exists():gt.land(gt.video_url(a),c,stem)
  x.update(done=True,sha=sha(dst),mean=gt.mean_db(dst))
 save(f,x);return x
if __name__=='__main__':
 ids=list(map(int,sys.argv[2:]))
 if sys.argv[1]=='submit':
  with gate(ids):
   for i in ids:
    request(i)
    x=read(screen/f'receipt{i}.json')
    if not x.get('sid') or (x.get('queue')or {}).get('queue_idx',0)>200:break
 else:
  for i in ids:print(i,str(fetch(i))[:210])
