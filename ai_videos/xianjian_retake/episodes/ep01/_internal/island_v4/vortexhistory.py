from vortexvoice import *
from urllib.parse import urlencode
for idx,(mode,query) in enumerate([('audio','有东西盯着我'),('audio_omni','怎么逆着风'),('audio_omni','一招剑法'),('audio','什么妖怪')]):
 p=dict(mode=mode,search=query,limit=10)
 try:
  a=invoke('GET /api/tools/history',p,lambda:mc.request('GET','/api/tools/history?'+urlencode(p),timeout=30))
  save(d/('history%d.json'%idx),a)
  print(mode,query, list(a),a.get('total'),len(a.get('items',[])),flush=True)
 except Exception as ex:print(str(ex)[:96])
