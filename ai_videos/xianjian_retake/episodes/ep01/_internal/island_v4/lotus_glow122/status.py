from voice import *
def get(name,folder):
 rid=read(folder/'request.json')['request_id']
 if any(f.suffix in {'.mp3','.wav','.m4a'}for f in (H/name).glob('*')):return
 j=log('GET /v1/jobs/'+rid,dict(job_id=rid,purpose='核对水阵对白录音进度及回执'),lambda:c.request('GET','/v1/jobs/'+rid,timeout=35))
 save(name+'state',dict(job=rid,state=j['state']))
 print(name,str({k:v for k,v in j.items()if k not in ['request','prompt','options','authorization','artifacts']})[:94],flush=True)
 if j['state']=='completed':fetch(name,rid)
get('shrine',I/'lotus_guanyin121')
get('pickup',I/'lotus_seed119')
