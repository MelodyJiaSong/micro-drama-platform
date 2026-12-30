from scout import *
sys.path.insert(0,str(I.parent/'s1_summit'))
from common_s import invoke,MediaClient,RequestLog
import time
w=I/'breeze45';d=w/'performance';c=MediaClient();rid=rd(d/'request.json')['request_id']
for n in range(18):
 z=invoke('GET /v1/jobs',dict(job_id=rid,purpose='第三集新版六句风咒心声回收'),lambda:c.request('GET',f'/v1/jobs/{rid}',timeout=30))
 wr(d/'last.json',z);print(z['state'],flush=True)
 if z['state']!='running'and z['state']!='queued':break
 time.sleep(39)
if z['state']=='completed':
 files=invoke('GET artifacts',dict(job_id=rid,output=rel(d)),lambda:c.download(rid,d))
 f=next(Path(x)for x in files if Path(x).suffix.lower()in ('.wav','.mp3','.m4a'))
 dest=d/'transcript.json';args=['transcribe','--audio',str(f),'--out',str(dest),'--authorization','核对新增六句林战心声。']
 if not (d/'asr.json').exists():
  wr(d/'asr.json',dict(sha=sha(f),path=rel(f)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(f),target=rel(dest)),lambda:c.provider_cli('creation',args))
 print(rel(f),dest.exists())
