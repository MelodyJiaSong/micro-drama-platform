from breezerelease import *
import common_s as m,uuid
from tools.gen_turntable_videos import video_url
from breezestatus import update
def resubmit(k,failed):
 file=T/'ledger'/(k+'.json');original=rd(file)
 assert original['status'] in ['failed','check']
 scoped=rd(T/'scope.json')
 shoot.work=T;shoot.groups=keys;shoot.pack=pack;shoot.scope=scoped;shoot.auth=auth
 assert sha(T/'ready.json')==sha(D/'production_checklist.json')
 assert k in keys and original['prompt']==scoped['packs'][k]['prompt']
 matches=[x for x in update() if x['key']==k and x['match']]
 assert all(x['state']=='fail' for x in matches)and any(x['sid']==failed for x in matches)
 z=shot_take.query(E,failed,None);assert z['gen_status']=='fail'and not video_url(z)
 assert z['prompt'].strip()==(pack(k)/'prompt.txt').read_text('utf8').strip()
 assert not z.get('credit_count')and 'upload' in z['fail_reason'].lower()and 'deadline exceeded'in z['fail_reason']
 assert len(matches)<3 and (T/'listen.json').exists()
 stamp=str(uuid.uuid5(uuid.NAMESPACE_URL,'retry-confirmed-asset-upload/'+failed))
 entry=T/'history'/('resubmit_'+failed+'.json');assert not entry.exists()
 trace=dict(when=m.stamp(),previous=original,confirmed=matches,reason=z['fail_reason'],previous_id=failed,attempt=stamp,new_id=None)
 m.save(entry,trace)
 shoot.guard(k)
 assert sha(file)==sha(file)and rd(file)==original
 os.environ['MEDIA_GENERATION_ATTEMPT']=stamp
 row=dict(key=k,status='submitting',time=m.stamp(),prompt=original['prompt'],attempt=stamp,replaces=failed)
 m.save(file,row)
 try:
  take=shot_take.submit(E,k,stage='final',no_draft='本版第三集已获授权。原任务上传阶段失败，无成片。只重传同一版。')
  if not take:raise RuntimeError('请核对本次回执')
  sid,credits,sent,meta=take;assert sid and sid!=failed and sent[1]['prompt_sha256']==row['prompt'] and meta['resolution']=='720p'
  trace['new_id']=sid;m.save(entry,trace)
  row.update(sid=sid,credits=credits,status='pending',accepted=m.stamp())
  m.save(file,row)
 except BaseException as e:
  row.update(status='check',error=str(e)[:240]);m.save(file,row);raise
 finally:os.environ.pop('MEDIA_GENERATION_ATTEMPT',None)
 shoot.collect(row)
if __name__=='__main__':resubmit(sys.argv[1],sys.argv[2])
