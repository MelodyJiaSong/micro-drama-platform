from units import *
i=int(sys.argv[1]);row=rows[i]
identifier=str(uuid.uuid5(uuid.UUID(bid),row['group']))
path=folder/f'{i}.json'
assert read(path)['request_id']==identifier
c=MediaClient()
r=log.invoke('media_generation_service','reviewed_status',dict(batch=bid,request_id=identifier,purpose='核对出片服务的唯一原请求与计费，禁止重发'),lambda:c.request('GET','/v1/reviewed-video/'+identifier,timeout=120))
print('Keys',list(r),flush=True)
print({k:str(x)[:165] for k,x in r.items()if k in ('state','submit_id','status','error','failure','credit_count','gen_status','request_id','reason')},flush=True)
write(W/('status_'+row['group']+'_'+str(int(time.time()))+'.json'),{k:x for k,x in r.items() if k in ('state','submit_id','status','credit_count','gen_status','request_id')})
