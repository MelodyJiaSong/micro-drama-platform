from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
H=Path(__file__).resolve().parent.relative_to(Path.cwd());I=H.parent;E=I.parents[1]
c=MediaClient();l=RequestLog(E)
def log(act,q,op):return l.invoke('media_generation_service',act,q,op)
def save(n,obj):(H/(n+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
def read(p):return json.loads(p.read_bytes())
def fetch(name,rid):
 j=log('GET /v1/jobs/'+rid,dict(job_id=rid,purpose='水阵119 核实既有雪莲子两句配音和当前状态',timeout=35),lambda:c.request('GET','/v1/jobs/'+rid,timeout=35))
 print(name,j['state'],str(j.get('error',''))[:100],flush=True)
 save(name+'state',dict(job=rid,state=j['state']))
 if j['state']=='completed':
  dest=H/name;dest.mkdir(exist_ok=True)
  files=log('GET artifacts',dict(job_id=rid,output=dest.as_posix()),lambda:c.download(rid,dest))
  print(files,flush=True)
  return True
if __name__=='__main__':
 for k,p in [('inner','film109/after/inner'),('leaf','ferry/adr/leaf')]:
  try:
   r=read(I/p/'request.json');assert r['options']['reference_asset_ids']==[read(I/'breeze45/performance/ref.json')['id']]
   if fetch(k,r['request_id']):break
  except Exception as ex:print(type(ex).__name__,str(ex)[:130])
