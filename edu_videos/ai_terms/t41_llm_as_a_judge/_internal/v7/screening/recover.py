from speak import here
from tools import media_audio as m
from tools.service_request import RequestLog
from tools.media_client import MediaClient
import sys,json
lid=sys.argv[1]
manifest=here/'audio'/lid/'gen.json'
spec=json.loads(manifest.read_text('utf8'))
prior=m.audio_request_id('seed_audio',spec['items'][0]['text'],1,spec['voice'])
client=MediaClient()
job=RequestLog(here).invoke('media_generation_service','GET /v1/jobs',dict(job_id=prior),lambda:client.request('GET','/v1/jobs/'+prior))
print(lid,prior,job['state'],flush=True)
assert job['state']=='failed' and not job.get('artifacts') and not job.get('result',{}).get('complete') and not job.get('result',{}).get('items')
assert not list(manifest.parent.glob('*.wav')) and 'retry_lines' not in spec
spec['retry_lines']=[lid]
spec.update(retry_of=prior,retry_reason='复查原请求已终态 failed，无可用产物或成功回执，原文与默认音色保持不变。')
manifest.write_text(json.dumps(spec,ensure_ascii=False,indent=1),encoding='utf8')
m.run_manifest(manifest,[])
