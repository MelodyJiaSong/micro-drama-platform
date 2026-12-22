from fetch import *
def query(m):
 p=m.parent;spec=json.loads(m.read_text('utf8'));item=spec['items'][0];opt=spec['voice'];r=media_audio.audio_request_id(spec['generation']['model'],item['text'],1,opt)
 body=dict(mode='audio',submit_id=r,wait_s=0,download=True)
 try:
  j=RequestLog(p).invoke('media_generation_service','POST /api/tools/jimeng/query',body,lambda:MediaClient().request('POST','/api/tools/jimeng/query',json=body,timeout=120))
  (p/'query.json').write_text(json.dumps(j,ensure_ascii=False),'utf8')
  print(p.parent.name,str(j)[:360],flush=True)
 except Exception as e:print(str(e)[:260],flush=True)
with ThreadPoolExecutor(3) as pool:list(pool.map(query,(here/'audio').glob('*/l*/gen.json')))
