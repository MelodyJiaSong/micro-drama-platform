"""Check the current preview without rendering video or claiming listening QC."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.edu_video import Topic
from tools.audio_preview import line_id, spoken

P = ROOT / 'edu_videos/data_history/t01_scd_quant'
OUT = P / 'reviews/event176'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: p.relative_to(ROOT).as_posix()
report = {'version': 'event176', 'languages': {}, 'remote_asr': 'not_run',
          'human_listening': 'pending', 'browser_playback': 'not_checked', 'video': 'not_rendered'}

for lang in ('zh', 'en'):
    suffix = '' if lang == 'zh' else '.en'
    topic = Topic(P, lang)
    manifest = json.loads((P / f'audio_manifest{suffix}.json').read_text(encoding='utf-8'))
    assert manifest['source_script_sha256'] == sha(topic.script_path)
    directory = P / 'audio/preview/event176' / ('' if lang == 'zh' else 'en')
    contract_path = directory / 'timeline.json'
    contract = json.loads(contract_path.read_text(encoding='utf-8'))
    shots = contract['shots']
    assert len(shots) == 18 and len(manifest['scenes']) == 6
    takes = json.loads((directory / 'lines/takes.json').read_text(encoding='utf-8'))
    active = []
    segments = {}
    cursor = 0
    for i, segment in enumerate(topic.segments()):
        group = shots[i*3:i*3+3]
        assert len(segment.lines) == len(group) == 3
        start = group[0]['start']
        lines = {}
        for j, (line, shot) in enumerate(zip(segment.lines, group), 1):
            assert shot['scene'] == segment.id and shot['id'] == f'{segment.id}_st{j}'
            assert shot['start'] == cursor and not shot['over_max']
            assert len(shot['lines']) == 1
            utterance = shot['lines'][0]
            assert 0 <= utterance['start'] < utterance['end'] <= shot['duration']
            lines[line.id] = [round(shot['start']-start+utterance[k], 3) for k in ('start','end')]
            key = line_id('Narrator', spoken(manifest, line.raw))
            take = takes[key]
            wave = ROOT / take['wav']
            record = json.loads(wave.with_suffix('.json').read_text(encoding='utf-8'))
            assert record['sha256'] == sha(wave)
            assert record['text'] == take['text'] == spoken(manifest, line.raw)
            assert take['qa_status'] == 'not_run_no_remote_asr'
            assert record['model'] == 'seed_audio' and record['voice_id'] == '7200262470802346557'
            assert record['voice_id'] == manifest['voices']['Narrator']['voice_id']
            if record.get('kind') == 'concatenated_remote_tts_segments':
                assert record['job_id'] is None and len(record['segments']) == 2
                assert ' '.join(s['text'] for s in record['segments']) == record['text']
                for piece in record['segments']:
                    assert sha(ROOT/piece['wav']) == piece['sha256']
                    original = json.loads((ROOT/piece['wav']).with_suffix('.json').read_text(encoding='utf-8'))
                    assert original['job_id'] == piece['job_id'] and original['text'] == piece['text']
                assert record['source_jobs'] == [s['job_id'] for s in record['segments']]
            active.append({'line':line.id,'wav':rel(wave),'sha256':sha(wave),'job_id':record['job_id'],
                           'source_jobs':record.get('source_jobs'), 'assembly':record.get('assembly')})
            cursor += shot['duration']
        segments[segment.id] = {'title': segment.title, 'offset': start,
                                'duration':sum(s['duration'] for s in group),'lines':lines}
    total = contract['total']
    assert cursor == total
    timeline = {'fps':30,'lang':lang,'total':total,'segments':segments,'estimated':False,
                'timing_status':'audio_preview_contract','source_script_sha256':sha(topic.script_path),
                'audio_contract':rel(contract_path),
                'note':'Actual preview timing only; production stems and dynamic video have not been created.'}
    topic.timeline_path.write_text(json.dumps(timeline,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    preview_path = P / f'audio_preview{suffix}.json'
    preview = json.loads(preview_path.read_text(encoding='utf-8'))
    assert preview['version'] == 'event176' and preview['duration'] == total
    assert len(preview['items']) == len(preview['cues']) == 18 and len(preview['chapters']) == 6
    audio = ROOT / preview['audio']
    assert audio == directory / 'preview.m4a'
    duration = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
                       '-of','default=noprint_wrappers=1:nokey=1',str(audio)],text=True).strip())
    assert abs(duration-total-.1) < .02, (duration,total)
    subprocess.run(['ffmpeg','-v','error','-i',str(audio),'-f','null','NUL'],check=True)
    query = urllib.parse.urlencode({'path':rel(audio)})
    req = urllib.request.Request('http://127.0.0.1:8766/api/media?'+query,headers={'Range':'bytes=0-1023'})
    with urllib.request.urlopen(req) as response:
        assert response.status == 206 and len(response.read()) == 1024
        content_range = response.headers['Content-Range']
    with urllib.request.urlopen('http://127.0.0.1:8766/api/file?'+urllib.parse.urlencode({'path':rel(preview_path)})) as response:
        wire = json.load(response)
    current = json.loads(wire['content'])
    assert current['version'] == 'event176' and current['audio'] == preview['audio']
    report['languages'][lang] = {'shots':18,'chapters':6,'duration':total,'encoded_duration':duration,
        'decoded':True,'range_status':206,'content_range':content_range,'preview_api_current':True,
        'audio':rel(audio),'audio_sha256':sha(audio),'active_lines':active}

events = [json.loads(s) for s in re.findall(r'```json\s*\n(.*?)\n```',(P/'request_log.md').read_text(encoding='utf-8'),re.S)]
jobs = {}
for event in events:
    job = event.get('response',{})
    if 'event176' in event.get('target','') and isinstance(job,dict) and 'id' in job and 'state' in job:
        jobs[job['id']] = job
credits = []
missing_receipts = []
for key, job in jobs.items():
    items = job.get('result',{}).get('items',[])
    receipts = [v['credits'] for v in items if 'credits' in v]
    if receipts:
        credits.extend(receipts)
    else:
        missing_receipts.append({'job_id':key,'state':job['state']})
report['service_jobs'] = {'states':{state:sum(j['state']==state for j in jobs.values()) for state in sorted({j['state'] for j in jobs.values()})},
    'reported_credits':sum(credits),'jobs_without_credit_receipt':missing_receipts,
    'note':'Only returned credit receipts are summed. Jobs without receipts have unknown charges.'}
(OUT/'preview_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({lang:data['duration'] for lang,data in report['languages'].items()}))
print(json.dumps(report['service_jobs']))
