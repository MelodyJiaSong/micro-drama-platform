import leafstatus as s
from watchwind import U,rd
for d in [s.dest,U/'watch',U/'boat']:
 s.dest=d;s.r=rd(d/'request.json')['request_id']
 print(d.name,flush=True)
 try:
  if s.check_take():
   print(''.join(x['text'] for x in s.words()))
 except Exception as ex:print(str(ex)[:140])

