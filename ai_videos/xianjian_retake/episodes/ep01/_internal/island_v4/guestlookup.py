from rimvoice import *
import leafstatus as s
for k in ['c4','c5']:
 s.dest=G/k;s.r=rd(s.dest/'request.json')['request_id']
 print(k,flush=True)
 try:
  if s.check_take():
   print(''.join(x['text'] for x in s.words()))
 except Exception as ex:print(type(ex),str(ex)[:166])
