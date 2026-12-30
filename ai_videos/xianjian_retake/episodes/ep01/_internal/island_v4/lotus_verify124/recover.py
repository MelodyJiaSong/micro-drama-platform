from voice import *
from urllib.parse import urlencode
for name in ['shrine','pickup']:
 rid=read(H/(name+'state.json'))['job']
 d=dict(mode='audio_omni',submit_id=rid,wait_s=3,download=True)
 try:
  j=log('POST /api/tools/jimeng/query',d,lambda:c.request('POST','/api/tools/jimeng/query',json=d,timeout=45))
  print(name, {k:str(v)[:125] for k,v in j.items() if k in ['id','state','complete','items','error','failure','mode','history_id','status']})
 except Exception as e: print(str(e)[:225])
