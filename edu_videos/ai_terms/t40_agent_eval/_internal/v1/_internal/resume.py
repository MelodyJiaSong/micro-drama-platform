from voice_batch import topic,run_manifest,Topic,LineRecords,json,sys
from tools.media_audio import audio_request_id,retry_for
from tools.media_client import MediaClient
from tools.service_request import RequestLog

lang,lid,prior=sys.argv[1:]
t=Topic(topic,lang)
client=MediaClient()
log=RequestLog(topic)
current=log.invoke('media_generation_service','GET /v1/jobs',{'job_id':prior},lambda:client.request('GET',f'/v1/jobs/{prior}'))
if current['state']!='failed' or current.get('artifacts') or current.get('result',{}).get('items') or current.get('result',{}).get('complete'):
    raise SystemExit('原任务仍需核查，不重试')
for manifest in (t.lines_dir/'batches').glob('*/gen.json'):
    spec=json.loads(manifest.read_text('utf8'))
    lines=[l for l in spec['items'] if l['id']==lid]
    if not lines:continue
    text=lines[0]['text']
    assert not (manifest.parent/(lid+'_s1.wav')).exists()
    req=current['request']
    assert req['prompt']==text and req['options']==spec['voice']
    assert audio_request_id(req['model'],text,1,req['options'],retry_for(spec,lid)[0])==prior
    spec.setdefault('retry_by_line',{})[lid]=dict(retry_of=prior,retry_reason='原任务复查终态 failed，无产物。保留原台词和音色，同一默认服务重试。')
    manifest.write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf8')
    run_manifest(manifest,[])
    break
else:
    raise ValueError(lid)
