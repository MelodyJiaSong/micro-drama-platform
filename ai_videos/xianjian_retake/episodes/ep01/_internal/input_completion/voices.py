from base import *
from tools.service_request import RequestLog
from tools.media_client import MediaClient
log=RequestLog(w.resolve());client=MediaClient()
cat=log.invoke('media_generation_service','GET /v1/models',{},lambda:client.request('GET','/v1/models'))
save(w/'remote_catalog.json',cat)
print([(v['id'],v.get('available')) for v in cat['models'] if '音' in str(v) or 'audio' in str(v)])
print(cat.keys())
