"""Verify source, audio, sentence captions and their actual time contract."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from tools.edu_video import Topic
from tools.audio_preview import line_id,spoken

P=ROOT/'edu_videos/data_history/t01_scd_quant'
VERSION='landing182'
OUT=P/'reviews'/VERSION
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:p.relative_to(ROOT).as_posix()
report={'version':VERSION,'languages':{},'remote_asr':'not_run','human_listening':'pending',
        'browser_playback':'not_checked','video':'not_rendered'}

def srt_time(t):
    n=round(t*1000)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'

for lang in ['zh','en']:
    suffix='' if lang=='zh' else '.en'
    topic=Topic(P,lang)
    manifest=json.loads((P/f'audio_manifest{suffix}.json').read_text(encoding='utf-8'))
    assert manifest['source_script_sha256']==sha(topic.script_path)
    directory=P/'audio/preview'/VERSION/('' if lang=='zh' else 'en')
    contract_path=directory/'timeline.json'
    contract=json.loads(contract_path.read_text(encoding='utf-8'))
    shots=contract['shots']
    assert len(shots)==24 and len(manifest['scenes'])==8
    takes=json.loads((directory/'lines/takes.json').read_text(encoding='utf-8'))
    segments={};active=[];cursor=0;expected_captions=[]
    for si,segment in enumerate(topic.segments()):
        assert len(segment.lines)==6
        group=shots[si*3:si*3+3]
        start=group[0]['start'];cues={}
        for j,shot in enumerate(group):
            assert shot['scene']==segment.id and shot['id']==f'{segment.id}_st{j+1}'
            assert shot['start']==cursor and not shot['over_max']
            assert len(shot['lines'])==2
            lines=segment.lines[j*2:j*2+2]
            for line,utterance in zip(lines,shot['lines']):
                assert 0<=utterance['start']<utterance['end']<=shot['duration']
                assert utterance['text']==line.text
                cues[line.id]=[round(shot['start']-start+utterance[k],3) for k in ['start','end']]
                key=line_id('Narrator',spoken(manifest,line.raw));take=takes[key]
                audio=ROOT/take['wav'];record=json.loads(audio.with_suffix('.json').read_text(encoding='utf-8'))
                assert record['sha256']==sha(audio)
                assert record['text']==take['text']==spoken(manifest,line.raw)
                assert record['model']=='seed_audio' and record['voice_id']==manifest['voices']['Narrator']['voice_id']
                assert take['qa_status']=='not_run_no_remote_asr'
                active.append({'line':line.id,'wav':rel(audio),'sha256':sha(audio),'job_id':record['job_id']})
                expected_captions.append({'line':line.id,'t':round(shot['start']+utterance['start'],2),
                    'end':round(shot['start']+utterance['end'],2),'text':line.text})
            cursor+=shot['duration']
        segments[segment.id]={'title':segment.title,'offset':start,'duration':sum(s['duration'] for s in group),'lines':cues}
    assert len(active)==48 and cursor==contract['total']
    preview_path=P/f'audio_preview{suffix}.json'
    preview=json.loads(preview_path.read_text(encoding='utf-8'))
    # The shared builder also inserts an entire shot transcript below the
    # player and on every card. This revision shows narration only via cues.
    for item in preview['items']:
        item.pop('subtitle',None)
    preview['caption_policy']='one_sentence_at_a_time'
    preview['source_script_sha256']=sha(topic.script_path)
    preview_path.write_text(json.dumps(preview,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    assert preview['version']==VERSION and preview['duration']==cursor
    assert len(preview['items'])==24 and len(preview['chapters'])==8 and len(preview['cues'])==48
    for index,(actual,expected) in enumerate(zip(preview['cues'],expected_captions)):
        assert all(actual[k]==expected[k] for k in ['t','end','text'])
        text=actual['text']
        assert len(re.findall(r'[。？！]' if lang=='zh' else r'[.!?]',text))==1
        assert len(text)<=60 if lang=='zh' else len(text.split())<=30
        if index:assert preview['cues'][index-1]['end']<=actual['t']
        mid=(actual['t']+actual['end'])/2
        assert sum(c['t']<=mid<c['end'] for c in preview['cues'])==1
    srt='\n\n'.join(f"{i}\n{srt_time(c['t'])} --> {srt_time(c['end'])}\n{c['text']}" for i,c in enumerate(preview['cues'],1))+'\n'
    (directory/'sentence_captions.srt').write_text(srt,encoding='utf-8')
    timeline={'fps':30,'lang':lang,'total':cursor,'segments':segments,'estimated':False,
        'timing_status':'per_sentence_audio_preview_contract','source_script_sha256':sha(topic.script_path),
        'audio_contract':rel(contract_path),'note':'Two actual sentence clips per visual shot; preview only, not a dynamic final.'}
    topic.timeline_path.write_text(json.dumps(timeline,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    audio=ROOT/preview['audio'];assert audio==directory/'preview.m4a'
    duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
        '-of','default=noprint_wrappers=1:nokey=1',str(audio)],text=True).strip())
    assert abs(duration-cursor-.1)<.02,(duration,cursor)
    subprocess.run(['ffmpeg','-v','error','-i',str(audio),'-f','null','NUL'],check=True)
    query=urllib.parse.urlencode({'path':rel(audio)})
    req=urllib.request.Request('http://127.0.0.1:8766/api/media?'+query,headers={'Range':'bytes=0-1023'})
    with urllib.request.urlopen(req) as response:
        assert response.status==206 and len(response.read())==1024
        content_range=response.headers['Content-Range']
    with urllib.request.urlopen('http://127.0.0.1:8766/api/file?'+urllib.parse.urlencode({'path':rel(preview_path)})) as response:
        wire=json.load(response)
    current=json.loads(wire['content']);assert current['version']==VERSION and current['audio']==preview['audio']
    report['languages'][lang]={'shots':24,'chapters':8,'sentences':48,'duration':cursor,'encoded_duration':duration,
        'max_caption_characters':max(len(c['text']) for c in preview['cues']),
        'caption_contract':'One sentence per cue;48 independent speech clips;no overlap;one active caption at every speech midpoint',
        'shot_transcript_paragraphs':0,
        'caption_file':rel(directory/'sentence_captions.srt'),'decoded':True,'range_status':206,
        'content_range':content_range,'preview_api_current':True,'audio':rel(audio),'audio_sha256':sha(audio),'active_lines':active}

events=[json.loads(s) for s in re.findall(r'```json\s*\n(.*?)\n```',(P/'request_log.md').read_text(encoding='utf-8'),re.S)]
jobs={}
for event in events:
    job=event.get('response',{})
    if VERSION in event.get('target','') and isinstance(job,dict) and 'id' in job and 'state' in job:jobs[job['id']]=job
existing=set(json.loads((OUT/'preexisting_job_ids.json').read_text(encoding='utf-8')))
fresh={k:j for k,j in jobs.items() if k not in existing};credits=[];missing=[]
for key,job in fresh.items():
    receipts=[v['credits'] for v in job.get('result',{}).get('items',[]) if 'credits' in v]
    if receipts:credits.extend(receipts)
    else:missing.append({'job_id':key,'state':job['state']})
report['service_jobs']={'new_states':{s:sum(j['state']==s for j in fresh.values()) for s in sorted({j['state'] for j in fresh.values()})},
    'reused_job_ids':[k for k in jobs if k in existing],'reported_new_job_credits':sum(credits),
    'jobs_without_credit_receipt':missing,'note':'Sum only returned receipts for job IDs absent from pre-run audit; missing charges remain unknown.'}
(OUT/'preview_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({lang:r['duration'] for lang,r in report['languages'].items()}))
print(json.dumps(report['service_jobs']))
