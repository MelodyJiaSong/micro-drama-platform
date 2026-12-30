from compare_prompt import *
from datetime import datetime,timezone
def measure_selection(key,folder):
 row,profile,old=run.prepare(key)
 new={k:compare_request(v) for k,v in old.items()}
 saved=folder/'run.json'
 if not saved.exists():
  folder.mkdir(parents=True,exist_ok=True)
  run.save(saved,dict(model=isolate.MODEL,profile=profile,policy=row['policy'],case=key,seal=row['seal'],validator=run.sha256(Path(__file__).with_name('compare_prompt.py').read_bytes()).hexdigest(),started=run.now()))
 info=blind.read_object(saved)
 assert info['seal']==row['seal'] and info['policy']==row['policy'] and info['validator']==run.sha256(Path(__file__).with_name('compare_prompt.py').read_bytes()).hexdigest()
 samples=[]
 for n in (1,2):
  order=list(new)
  secrets.SystemRandom().shuffle(order)
  for side in order:
   i=len(samples)+1
   p=folder/f'{i}.request.json'
   r=folder/f'{i}.receipt.json'
   if not p.exists():run.save(p,dict(side=side,request=new[side],round=n,nonce=secrets.token_hex(16),started=run.now()))
   k=blind.read_object(p)
   if not r.exists():run.save(r,isolate.invoke(k['request'],k['nonce']))
   samples.append(dict(k,receipt=blind.read_object(r)))
   print(key,i,flush=True)
 record,result=run.evaluate(row,profile,new,samples)
 if not (folder/'assessment.json').exists():
  run.save(folder/'measurement.json',record)
  run.save(folder/'assessment.json',result)
  run.save(folder/'complete.json',{'finished':run.now()})
 assert result==blind.read_object(folder/'assessment.json') and record==blind.read_object(folder/'measurement.json')
 print(key,result['score'],flush=True)
 return result['status']=='pass'
if __name__=='__main__':
 ok=[]
 for key in ['TC-0042','TC-0044','TC-0038','TC-0046','TC-0037','TC-0040']:
  ok.append(measure_selection(key,H/'isolated-comparison-v2'/key))
  if len(ok)==2 and not all(ok):break
 sys.exit(0 if all(ok) else 1)
