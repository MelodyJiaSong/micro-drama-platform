"""只在原调用明确终态失败、未返回任何图片且有请求审计时恢复原任务内容，保留独立的新回执。"""
from stock import *
from concurrent.futures import ThreadPoolExecutor
def duplicate(k,angle,old,new):
 src=file(k,angle,old);dst=file(k,angle,new)
 assert not src.exists()and not dst.exists()and not dst.with_suffix('.log').exists(),(src,dst)
 errors=src.with_suffix('.log').read_text('utf8').replace(chr(92)+'"','"')
 assert '"status": "failed"' in errors and 'FAILED:'in errors and any(e in errors.lower()for e in ('network','网络','connection','10054','请求发送失败')),src
 logs=ar.photo_events(RequestLog(src).path)
 matches=[(key,z)for key,z in logs.items() if z.get('request',{}).get('target')and Path(z['request']['target']).resolve()==src]
 assert len(matches)==1 and 'error'in matches[0][1] and 'result'not in matches[0][1]
 rid,e=matches[0];v=e['request']['request']
 paths=[Path(q['path'])for q in v['references']]
 assert all(q.is_file()and sha(q)==r['sha256'] for q,r in zip(paths,v['references']))
 print('恢复已失败请求',rid,k,angle,old,new,flush=True)
 return k,angle,v['prompt'],paths,'hd%02d'%new
if __name__=='__main__':
 jobs=[]
 for arg in sys.argv[1:]:
  a,v,i,j=arg.split('.');jobs.append(duplicate(a,v,int(i),int(j)))
 with ThreadPoolExecutor(max_workers=2)as pool:
  for t in pool.map(lambda a:render(*a),jobs):pass
