from take113 import *
def produce(k):
 try:send(k)
 except Exception as ex:print(now(),k,'dispatch stopped',type(ex).__name__,str(ex)[:180],flush=True)
def report(subset):
 runs={};cost=0
 for k in subset:
  d=W/k
  col=lambda s:(d/s).is_file()
  rec=read(d/'receipt.json')if col('receipt.json')else {}
  st=read(d/'status.json')if col('status.json')else {}
  if col('video.json'):state='downloaded'
  elif st.get('status'):state=st['status']
  elif rec.get('gen_status'):state=rec['gen_status']
  elif col('dispatch_error.txt'):state='needs_receipt'
  elif col('sent.json'):state='submitted_unknown'
  else:state='not_sent'
  runs[k]=dict(state=state,sid=rec.get('submit_id'),est=st.get('est',rec.get('estimated_remaining_seconds')),reason=st.get('reason',rec.get('fail_reason','')))
  if isinstance(rec.get('credit_count'),(int,float)):cost+=rec['credit_count']
 counts={v:sum(r['state']==v for r in runs.values())for v in sorted(set(r['state']for r in runs.values()))}
 save(W/'progress.json',dict(at=now(),counts=counts,submitted=sum(bool(r['sid'])for r in runs.values()),quoted=cost,groups=runs))
 print(now(),counts,flush=True)
 return all(r['state']in('downloaded','fail','failed','cancelled','needs_receipt')for r in runs.values())
if __name__=='__main__':
 if 'check' in sys.argv:verify(True)
 if 'send' in sys.argv:
  subset=verify()
  produce(subset[0])
  assert (W/subset[0]/'receipt.json').exists() and read(W/subset[0]/'receipt.json').get('submit_id')
  assert read(W/subset[0]/'receipt.json').get('gen_status')not in ['fail','failed']
  with ThreadPoolExecutor(3)as pool:list(pool.map(produce,subset[1:]))
  report(subset)
 if 'report'in sys.argv:report(read(W/'scope.json')['groups'])
 if 'poll'in sys.argv or 'once'in sys.argv:
  subset=read(W/'scope.json')['groups']
  for i in range(180 if 'poll'in sys.argv else 1):
   with ThreadPoolExecutor(3)as pool:list(pool.map(collect,subset))
   if report(subset) or 'once'in sys.argv:break
   time.sleep(60)

