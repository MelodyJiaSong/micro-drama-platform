from supply import *
from tools.media_audio import run_manifest
def cast_audio(k):
 i,name,text=cases[k];folder=cache/k
 if take(k):return
 if (folder/'ticket.json').exists():
  try:
   a=status(read(folder/'ticket.json')['request_id'])
   save(folder/'recheck.json',a)
   if a['state']=='completed':resume(folder/'ticket.json');return
   if a['state']!='failed':return
  except Exception as ex:
   if 'HTTP 404'not in str(ex) or 'Unknown job'not in str(ex):raise
   save(folder/'nosubmit.json',dict(error=str(ex),time=time.time()))
 out=folder/'recut';out.mkdir(parents=True,exist_ok=True)
 source=actual(i)
 clip=cache/f'voice_ref{i}.mp3'
 assert source
 if not clip.exists():ff('-i',source,'-vn','-t',4.8,'-ac',1,'-ar',48000,'-b:a','160k',clip)
 assetinfo=clip.with_suffix('.json')
 if not assetinfo.exists():
  result=call('POST /v1/assets',{'path':str(clip),'sha256':sha(clip)},lambda:MediaClient().upload(clip))
  save(assetinfo,dict(asset=result['id'],sha=sha(clip)))
 spec=out/'manifest.json'
 save(spec,dict(generation=dict(model=jm,options=dict(reference_asset_ids=[read(assetinfo)['asset']])),items=[dict(id=k,text='沿用参考的音色，声线和年龄。普通话，'+styles[k]+'。电影对白录音，只说一句：“'+text+'”')]))
 run_manifest(spec,[k])
 info=read(out/'_internal/records.json')['records'][k+'_s1.json']
 dest=out/info['audio'];assert sha(dest)==info['sha256']
 save(folder/'result.json',dict(who=name,text=text,path='recut/'+dest.name,sha=sha(dest),rid=info['job_id']))
if __name__=='__main__':
 HotspotReviewGate().check(cache,'pre_audio')
 for k in sys.argv[1:]:
  try:cast_audio(k)
  except Exception as ex:print(k,str(ex)[:130],flush=True)
