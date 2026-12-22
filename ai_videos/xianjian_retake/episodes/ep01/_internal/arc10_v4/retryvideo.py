from audition import *
def confirm(i):
 old=screen/f'receipt{i}.json'
 a=read(old)
 assert a['state']=='fail' and a['error'].startswith('upload resource')
 sid=a['sid']
 response=gt.cli('query_result','--submit_id='+sid,timeout=120,target=actor(i)) or {}
 err=str(response.get('fail_reason',''))
 ok=response.get('gen_status')=='fail' and err.startswith('upload resource') and not gt.video_url(response)
 print(i,ok,err[-96:] if not 'https://'in err[-100:] else 'upload failure',flush=True)
 if not ok:return
 target=screen/f'failed_upload_{i}.json'
 save(target,dict(sid=sid,upload_failed=ok,source=sha(old),reason=err.split('":')[-1][:90]))
def safe(i):
 old=screen/f'receipt{i}.json'
 status=read(screen/f'failed_upload_{i}.json')
 assert status['upload_failed'] and sha(old)==status['source']
 check(i)
 c=actor(i);info=read(screen/f'c{i}.json')
 ticket=screen/f'uploadretry_{i}.json'
 if ticket.exists():return
 orig=read(old)
 assert orig['sid']==status['sid'] and not (c/(c.name+'_turntable.mp4')).exists()
 image=screen/f'cast_{i}_ref.png'
 shutil.copyfile(root/info['source'],image)
 assert sha(image)==info['sha']
 args=['multimodal2video','--image',str(image),'--prompt='+info['prompt'],'--duration=5','--ratio=9:16','--video_resolution=720p','--model_version=seedance2.5','--poll=0']
 with ticket.open('x',encoding='utf8')as o:json.dump(dict(previous=orig,at=time.time(),reason='确认参考图片上传失败且未进入生成，使用同一张图原像素重传一次'),o)
 a=gt.cli(*args,timeout=600,target=c)or {}
 if not a.get('submit_id'):print('no sid',i);return
 sid=a['submit_id']
 save(old,dict(sid=sid,state=a.get('gen_status'),previous=status['sid']))
 with ledger_lock:gt.ledger(chars,sid,c.name)
 print(i,str(fetch(i))[:108],flush=True)
if __name__=='__main__':
 ids=list(map(int,sys.argv[2:]))
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  if sys.argv[1]=='query':list(pool.map(confirm,ids))
  else:
   with gate(ids):list(pool.map(safe,ids))
