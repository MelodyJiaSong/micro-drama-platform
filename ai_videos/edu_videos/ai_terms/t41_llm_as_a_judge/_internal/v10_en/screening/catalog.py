from speaker import here
from tools.service_request import RequestLog
from tools.media_client import MediaClient
import json
doc=RequestLog(here).invoke("media_generation_service","GET /v1/models",{},lambda:MediaClient().request('GET','/v1/models'))
print(doc.get('default_voice_model'))
m=next(x for x in doc['models'] if x['id']=='seed_audio_1.5')
(here/'catalog.json').write_text(json.dumps(m,ensure_ascii=False,indent=1),'utf8')
print(m.keys(),str(m)[:650])
