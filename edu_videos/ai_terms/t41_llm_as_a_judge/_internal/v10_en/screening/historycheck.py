from fetch import *
from urllib.parse import urlencode
c=MediaClient()
for term in ['An LLM judge is','Suppose two versions','You can scale a lot']:
 args={'mode':'audio','limit':15,'search':term}
 path='/api/tools/history?'+urlencode(args)
 data=RequestLog(here).invoke('media_generation_service','GET /api/tools/history',args,lambda:c.request('GET',path,timeout=40))
 print(term, list(data.keys()),str(data)[:470])
