from leafvoice import *
from tools.media_client import HttpClient
from urllib.parse import urlencode
r=rd(dest/'request.json')['request_id']
assert r=='8a56fbfe-2d6e-56a2-8401-97fedb75091b'
def check_take():
 if (dest/'take.json').exists():return True
 payload=dict(submit_id=r,mode='audio_omni',wait_s=7,download=True)
 q=invoke('POST /api/tools/jimeng/query',payload,lambda:mc.request('POST','/api/tools/jimeng/query',json=payload,timeout=60))
 save(dest/'receipt.json',q)
 data=q['result']
 print(time.strftime('%H:%M:%S'),data.get('status'),data.get('state'),len(q.get('artifacts',[])),flush=True)
 if data.get('state') in ['failed','cancelled','error'] or data.get('status')==30:raise RuntimeError('recording unavailable')
 if not data.get('complete'):return False
 artifact=next(x for x in q['artifacts']if x['kind']=='audio' and x['submit_id']==r)
 name=artifact['name']
 assert Path(name).name==name and Path(name).suffix.lower()in {'.mp3','.wav','.m4a','.aac'}
 p=dest/name
 def fetch():
  with HttpClient(timeout=110,trust_env=False)as c:
   response=c.get(mc.url+'/api/tools/artifact?'+urlencode(dict(submit_id=r,name=name)),headers=mc.headers);response.raise_for_status()
   if p.exists():assert p.read_bytes()==response.content
   else:p.write_bytes(response.content)
  return dict(src=rel(p),sha=sha(p))
 take=invoke('GET /api/tools/artifact',dict(submit_id=r,name=name,output=rel(p)),fetch)
 save(dest/'take.json',take)
 return True
def words():
 assert (dest/'take.json').exists()
 p=R/rd(dest/'take.json')['src']
 assert sha(p)==rd(dest/'take.json')['sha']
 f=dest/'words.json'
 if not f.exists()and not (dest/'asr.json').exists():
  args=['transcribe','--audio',str(p),'--out',str(f),'--authorization','第三集林战两处心声听审和分句对时']
  save(dest/'asr.json',dict(args=args,sha=sha(p)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(p),target=rel(f)),lambda:mc.provider_cli('creation',args))
 assert f.exists()
 return rd(f)['actual_transcription']['words']
if __name__=='__main__':
 if check_take():print(''.join(w['text']for w in words()))

