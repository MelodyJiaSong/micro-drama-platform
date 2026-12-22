"""Generate only changed Chinese lines through the media service; resume stable jobs."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import time
import uuid

ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
from tools.character_dialogue import CharacterDialogueReview

TOPIC=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
OUT=TOPIC/'audio/reference276'
AUTH='用户follow-up276要求把不用每个地方都用一遍的重复段落压缩到一两句，承接更新配音和预览授权。沿用林凯长期参考声样，不生成Seedance动态视频。'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    temporary=p.with_suffix(p.suffix+'.tmp')
    temporary.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    temporary.replace(p)

def main():
    CharacterDialogueReview(TOPIC).require_pass()
    OUT.mkdir(parents=True,exist_ok=True)
    client=MediaClient();log=RequestLog(OUT)
    catalog=log.invoke('media_generation_service','GET /v1/models',{},lambda:client.request('GET','/v1/models'))
    model=catalog['default_voice_model']
    assert next(m for m in catalog['models'] if m['id']==model)['available']
    plan=read(TOPIC/'storyboard/plan_v7.json')
    shot_by_line={key:s['id'] for c in plan['scenes'] for s in c['shots'] for key in s['lines']}
    rows=[{'id':key,'speaker':{'林':'林','凯':'阿凯'}[speaker],'expected_text':text,'shot':shot_by_line[key]} for key,speaker,text in re.findall(r'^- (l\d+): \[([^\]]+)\] (.+)$',(TOPIC/'script.md').read_text(encoding='utf-8'),re.M)]
    old={j['id']:j for j in read(TOPIC/'audio/reference274/run.json')['jobs']}
    changed=[r for r in rows if old[r['id']]['expected_text']!=r['expected_text']]
    reused=[dict(old[r['id']]) for r in rows if old[r['id']]['expected_text']==r['expected_text']]
    assets={}
    for speaker,slug in [('林','lin'),('阿凯','kai')]:
        if not any(row['speaker']==speaker for row in changed):continue
        voice=read(TOPIC.parent/f'_shared/cast/{slug}/voice.json')['voices']['zh']
        reference=ROOT/voice['reference']
        asset=log.invoke('media_generation_service','POST /v1/assets',{'file':reference,'speaker':speaker},lambda reference=reference:client.upload(reference))
        assets[speaker]={'id':asset['id'],'path':voice['reference'],'sha256':sha(reference)}
    write(OUT/'assets.json',assets)
    write(OUT/'authorization.json',{'quote':'不用每个地方都用一边有点啰嗦，一两句就能讲清楚了','authorization':AUTH,'new_seedance_video':False,'old_preview_tts_allowed':False})
    result={'followup':276,'lang':'zh','authorization':AUTH,'script_sha256':sha(TOPIC/'script.md'),'old_preview_tts_allowed':False,'jobs':reused,'reused_previous_lines':[r['id'] for r in reused],'changed_lines':[r['id'] for r in changed]}
    write(OUT/'run.json',result)
    pronunciation=read(TOPIC/'pronunciation.json')
    def generate(row):
        folder=OUT/row['speaker'];folder.mkdir(parents=True,exist_ok=True)
        receipt=folder/f"{row['id']}.json"
        if receipt.exists():
            done=read(receipt)
            if done.get('expected_text')==row['expected_text'] and (TOPIC/done['wav']).exists() and sha(TOPIC/done['wav'])==done['sha256']:
                return done
        options={'reference_asset_ids':[assets[row['speaker']]['id']]}
        prompt='严格使用参考音频中说话人的音色、性别和声线，像面对面交流一样自然，保持正常语速和完整词尾。不要音乐、音效、解释或额外的话。只朗读以下台词：\n'+row['expected_text']
        terms=[t for t in pronunciation['terms'] if t['lang']=='zh' and row['shot'] in t['shots'] and row['speaker'] in t['speakers']]
        if terms:prompt+='\n\n读音提示只用于发声，不要读出来：'+'；'.join(f"{t['display']}：{t['spoken']}" for t in terms)
        request_id=str(uuid.uuid5(uuid.NAMESPACE_URL,json.dumps(['chip276',model,row['speaker'],assets[row['speaker']]['sha256'],prompt],ensure_ascii=False)))
        attempt=''
        original_state=folder/f"{row['id']}.state.json"
        if original_state.exists() and read(original_state).get('state')=='failed':
            # Only an explicit terminal failure permits one new generation.
            # Keep the original receipt; unknown/timeouts never enter here.
            failed=read(original_state)
            request_id=str(uuid.uuid5(uuid.NAMESPACE_URL,request_id+':explicit-failure-retry1'))
            attempt='.retry1'
            write(folder/f"{row['id']}.retry1.reason.json",{'original_job_id':failed['id'],'original_state':'failed',
                'failure':failed.get('result',{}).get('failure'),'retry_request_id':request_id,
                'same_model':model,'authorization':AUTH,'maximum_new_attempts':1})
        request={'model':model,'prompt':prompt,'options':options,'request_id':request_id,'authorization':AUTH}
        write(folder/f"{row['id']}{attempt}.request.json",request)
        job=log.invoke('media_generation_service','POST /v1/jobs',request,lambda:client.generate(model,prompt,options,request_id=request_id,authorization=AUTH))
        deadline=time.monotonic()+1800
        while (job.get('state') or job.get('status')) not in {'completed','failed','error','unknown'}:
            if time.monotonic()>deadline:raise RuntimeError(f"Job remains pending: {job['id']}; do not resubmit")
            time.sleep(8)
            job=log.invoke('media_generation_service','GET /v1/jobs',{'job_id':job['id']},lambda:client.request('GET',f"/v1/jobs/{job['id']}"))
        write(folder/f"{row['id']}{attempt}.state.json",RequestLog.sanitize(job))
        if (job.get('state') or job.get('status'))!='completed':raise RuntimeError(f"{row['id']} job {job['id']} did not complete: {job.get('state') or job.get('status')}")
        files=log.invoke('media_generation_service','GET artifacts',{'job_id':job['id'],'output':str(folder/row['id'])},lambda:client.download(job['id'],folder/row['id']))
        audio=next(Path(f) for f in files if Path(f).suffix.lower() in {'.mp3','.wav','.m4a'})
        wav=folder/f"{row['id']}_s1.wav"
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(audio),'-ar','48000','-ac','1','-c:a','pcm_s24le',str(wav)],check=True)
        record={**row,'wav':wav.relative_to(TOPIC).as_posix(),'sha256':sha(wav),'request_id':request_id,'job_id':job['id'],'model':model,'options':options,'prompt':prompt}
        write(receipt,record)
        return record
    failures=[]
    print(f'Generate {len(changed)} changed lines; reuse {len(reused)} exact-matching lines',flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures={pool.submit(generate,r):r for r in changed}
        for future in as_completed(futures):
            try:
                record=future.result();result['jobs'].append(record)
                write(OUT/'run.json',result)
                print('COMPLETE',record['id'],len(result['jobs']),f'/{len(rows)}',flush=True)
            except Exception as exc:
                failures.append({'line':futures[future]['id'],'error':str(exc)})
                print('FAILED',futures[future]['id'],str(exc),flush=True)
    result['failures']=failures
    order={r['id']:i for i,r in enumerate(rows)}
    result['jobs'].sort(key=lambda j:order[j['id']])
    write(OUT/'run.json',result)
    if failures:raise RuntimeError(f'{len(failures)} lines incomplete; stable job receipts retained')
    assert len(result['jobs'])==len(rows)

if __name__=='__main__':main()
