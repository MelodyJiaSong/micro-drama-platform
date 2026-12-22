from speech import *
def query(key):
 folder=cache/key
 folder.mkdir(exist_ok=True)
 if (folder/'result.json').exists():return
 a=read(folder/'ticket.json') if (folder/'ticket.json').exists() else read(cache/(key+'.json'))['request']
 rid=a['request_id']
 job=status(rid)
 submit=job.get('result',{}).get('submit_id') or rid
 if job.get('artifacts'):print(key,'artifacts',flush=True);return
 record=folder/f'query_{time.time_ns()}.json'
 info=dict(submit_id=submit,wait_s=0,download=True,target=str(record))
 r=call('GET existing audio job and download via media_generation_service',info,lambda:MediaClient().provider('jimeng_api','query',(submit,),dict(target=record,wait_s=0,download=True)))
 print(key,r.get('status'),r.get('complete'),str(r.get('failure',''))[:110],list(r.keys()),[f.name for f in folder.glob('*')][:6],flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:
  try:query(k)
  except Exception as e:print(k,str(e)[:155],flush=True)
