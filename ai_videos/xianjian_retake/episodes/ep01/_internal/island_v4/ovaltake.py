from ovalstory import *
import sys,datetime,uuid
sys.path.insert(0,str(R))
from tools.media_client import MediaClient
from tools.production_checklist import ProductionChecklist
from tools.service_request import RequestLog
T=U/'single_wide';T.mkdir(exist_ok=True)
log=RequestLog(E)
say='按照故事板的referenc而图片，出一次战斗视频，我看看效果'
d=rd(U/'selection.json')
if __name__=='__main__':
 if not(T/'models.json').exists():
  wr(T/'models.json',log.invoke('media_generation_service','GET /v1/models',dict(purpose='EP03 林战远景五图单次试拍，核对 720p 多图入口'),lambda:MediaClient().request('GET','/v1/models',timeout=28)))
 print([(x['id'],x['available'])for x in rd(T/'models.json')['models']if 'video'in x['id']or 'dream'in x['id']])
 print(rd(D/'production_checklist.json')['items'].keys())
 print([(r['id'],sha(R/r['src'])==r['sha'])for r in d['candidates']])
 heard=rd(I/'listen.json');print(heard['sheet']==sha(R/heard['source']),heard['audio']==sha(R/rd(R/heard['source'])['audio']))
