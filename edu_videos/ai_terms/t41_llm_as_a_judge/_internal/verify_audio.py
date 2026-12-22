"""Verify mixed previews, register actual remote ASR words, and publish only verified pairs."""
from pathlib import Path
from collections import Counter
import hashlib, json, re, sys, subprocess, shutil
import numpy as np
import soundfile as sf
from PIL import Image

topic=Path(__file__).resolve().parents[1]
root=topic.parents[2]
sys.path[:0]=[str(root/'tools'),str(root)]
from tools import edu_video as ev, edu_review as er
from tools.media_audio import LineRecords

review=topic/'_internal/reviews/engineering_r3'
out=topic/'_internal/reviews/engineering'
load=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:p.resolve().relative_to(root).as_posix()
def save(p,obj):
    body=json.dumps(obj,ensure_ascii=False,indent=2)+'\n'
    p.write_text(body,encoding='utf8',newline='\n')

def account():
    history=(topic/'_internal/request_log.md').read_bytes()
    assert hashlib.sha256(history[:6999665]).hexdigest()=='5c86a988ee494adf904cc93ffcf408ef4db661c991c0f0d41ee5f3d6b4365d1a'
    events=[json.loads(s) for s in re.findall(r'```json\s*(.*?)\s*```',history[6999665:].decode('utf8'),re.S)]
    requests={};results={};jobs={};received=set();asrs={}
    for e in events:
        key=e['request_id']
        assert e['provider']=='media_generation_service'
        if e['event']=='request':
            requests[key]=e
            continue
        assert e['event']=='result' and key in requests and key not in results
        assert requests[key]['operation']==e['operation'] and requests[key]['request_fingerprint']==e['request_fingerprint']
        results[key]=e
        req=requests[key]['request'];resp=e['response']
        if 'jobs' in e['operation']:
            jobs[resp['id']]=resp
        if e['operation']=='GET artifacts' and resp:received.add(req['job_id'])
        if e['operation']=='creation transcribe':
            assert resp['returncode']==0
            asrs[req['source_sha256']]=key
    assert requests.keys()==results.keys()
    assert all(j['state'] in ('completed','failed') for j in jobs.values())
    failed={i for i,j in jobs.items() if j['state']=='failed'}
    assert all(not jobs[i].get('artifacts') and not jobs[i]['result'].get('items') for i in failed)
    ok=set(jobs)-failed
    assert received==ok
    lines={};seen=set();recovered={}
    for lang in ('zh','en'):
        base=ev.Topic(topic,lang).lines_dir
        for name,rec in LineRecords(base).records.items():
            if 'job_id' not in rec or name.endswith('.words.json'):continue
            key=rec['job_id']
            assert key in received and key==rec['request_id'] and key not in seen
            assert rec['sha256']==sha(base/rec['audio'])
            job=jobs[key]
            assert job['result']['complete'] and job['request']['prompt']==rec['text']
            assert job['request']['model']==rec['model']
            assert job['request']['options']==rec['options']
            if rec['retry_of']:recovered[rec['retry_of']]=key
            seen.add(key)
            row={k:rec.get(k) for k in ('job_id','request_id','retry_of','model','voice_id','sha256','attempt')}
            row['credits']=sum(it['credits'] for it in job['result']['items'])
            lines[lang+'/'+name]=row
    assert seen==ok and set(recovered)==failed
    receipt=dict(base_bytes=6999665,captured_log_bytes=len(history),log_sha256=hashlib.sha256(history).hexdigest(),
                 service='media_generation_service',calls=dict(Counter(e['operation'] for e in requests.values())),
                 successful=len(ok),failed_recovered=recovered,remote_asr=asrs,lines=lines,
                 reported_voice_credits=sum(row['credits'] for row in lines.values()),
                 other_fees='无单列回执，不将未列费用计为零。')
    save(out/'tts_receipts.json',receipt)
    print('audited calls',receipt['calls'],'voice credits',receipt['reported_voice_credits'])
    return receipt

def verify(lang,ledger):
    t=ev.Topic(topic,lang)
    base=t.lines_dir
    records=LineRecords(base)
    directory=topic/'audio/preview_engineering'/(''if lang=='zh'else'en')
    stream=directory/'preview.m4a'
    clock=load(t.timeline_path)
    assert not clock.get('estimated')
    digest=sha(stream)
    meta=load(directory/'manifest.json')
    assert meta['audio']==rel(stream) and meta['version']==review.name and meta['lang']==lang
    path=directory/f'transcript_{digest[:12]}.json'
    transcript=load(path)
    assert transcript['source_sha256']==digest and transcript['http_status']==200 and digest in ledger['remote_asr']
    words=transcript['actual_transcription']['words']
    assert words
    comp=load(directory/'compare.json')
    total=clock['total']
    assert 180<=total<=300 and total==meta['duration']
    # Confirm the actual encoded stream, including the 100 ms tail in audio_preview.mix.
    probe=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,sample_rate,channels','-of','json',str(stream)],capture_output=True,check=True)
    spec=json.loads(probe.stdout)
    assert len(spec['streams'])==1 and spec['streams'][0]['codec_name']=='aac'
    actual=float(spec['format']['duration'])
    assert abs(actual-total)<.2
    cmd=['ffmpeg','-v','info','-nostats','-i',str(stream),'-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-']
    measure_file=out/f'loudness_{lang}_{digest[:12]}.json'
    if measure_file.exists() and load(measure_file)['sha256']==digest:
        measurements=load(measure_file)['measurements']
    else:
        decoded=subprocess.run(cmd,capture_output=True,check=True,encoding='utf8',errors='replace')
        measurements,_=json.JSONDecoder().raw_decode(decoded.stderr[decoded.stderr.rindex('{'):])
        save(measure_file,dict(sha256=digest,measurements=measurements))
    lufs=float(measurements['input_i'])
    peak=float(measurements['input_tp'])
    assert er.LUFS[0]<=lufs<=er.LUFS[1] and peak<0,measurements
    raw,sr=sf.read(directory/'preview.wav',dtype='float32')
    assert sr==ev.SR and len(raw)>=total*sr
    entries=[];by_id={}
    for seg in t.segments():
        pos=clock['segments'][seg.id]
        for ln in seg.lines:
            w=t.wav(ln.id)
            record=records.get(w.with_suffix('.json').name)
            assert sha(w)==record['sha256']
            sent=record['text']
            if record.get('type')=='edit':
                assert record['source_sha256']==sha(base/record['source_audio'])
                remote_id=record['source_job_id']
            else:
                remote_id=record['job_id']
            if sent!=ln.say:
                rule=load(base/'batches'/f"pickup_{ln.id}_{record['attempt']}"/'review.json')
                assert rule['display']==ln.say and sent==rule['spoken']
            start,end=[round(pos['offset']+s,3) for s in pos['lines'][ln.id]]
            subset=[x for x in words if start-.15<=(x['start']+x['end'])/2<=end+.15]
            hyp=''.join(x['text']for x in subset)
            assert hyp.strip() and hyp.strip()==comp[ln.id]['heard'].strip(),(ln.id,hyp,comp[ln.id]['heard'])
            err=(ev.cer if lang=='zh' else ev.wer)(ln.say,hyp)
            limit=ev.CER_LIMIT if lang=='zh' else ev.WER_LIMIT
            assert err<=limit,(ln.id,err,hyp)
            take=ev.trimmed(w)
            # The pre-encode PCM must equal the selected trimmed source up to 16-bit quantization.
            offset=int(start*sr)
            delta=float(np.max(np.abs(raw[offset:offset+len(take)]-take)))
            assert delta<0.00004,(ln.id,delta)
            rate=ev.units(ln.say,lang)*sr/len(take)
            assert ev.RATE[lang][0]<=rate<=ev.RATE[lang][1],(ln.id,rate)
            records.put(w.with_suffix('.words.json').name,dict(text=ln.say,hyp=hyp,source=rel(stream),source_sha256=digest,
                        selected_wav_sha256=sha(w),start=start,end=end,transcript=rel(path),transcript_sha256=sha(path),
                        scope='whole_preview_remote_words_at_original_timestamps',words=subset))
            entry=dict(id=ln.id,selected=rel(w),sha256=sha(w),job=remote_id,err=round(err,5),rate=round(rate,3),start=start,end=end,
                       exact_input=sent==ln.say,edited=record.get('type')=='edit')
            entries.append(entry);by_id[ln.id]=ln
    items=meta['items']
    chapters=meta['chapters']
    cues=meta['cues']
    assert len(entries)==len(by_id)==21 and len(items)==26 and len(chapters)==6
    assert items[0]['t']==chapters[0]['t']==0 and items[-1]['end']==total
    assert all(a['end']==b['t'] for a,b in zip(items,items[1:]))
    assert all(c['t']==min(x['t'] for x in items if x['chapter']==c['id']) for c in chapters)
    count=0
    plain=lambda s:re.sub(r'\W+','',s.lower())
    for item in items:
        image=root/item['image']
        assert image.resolve().is_relative_to(topic)
        with Image.open(image) as im:
            assert im.width*9==im.height*16 and im.width>=1280
            im.verify()
        own=[c for c in cues if item['t']-.0001<=c['t']<item['end']-.0001]
        count+=len(own)
        if 'subtitle' not in item:
            assert not own and item['end']-item['t']>=2.5
            continue
        lid=item['title'].split()[0]
        assert by_id[lid].text==item['subtitle']
        assert plain(''.join(c['text'] for c in own))==plain(item['subtitle'])
        assert own and own[-1]['end']<=item['end']+.001
    assert count==len(cues)
    srt=er.srt_rows(directory/'preview.srt')
    assert len(srt)==len(cues)
    speeds=[]
    for i,((a,b,txt),c) in enumerate(zip(srt,cues)):
        assert abs(a-c['t'])<.002 and abs(b-c['end'])<.002 and txt==c['text']
        assert i==0 or cues[i-1]['end']<=c['t']
        n=len(ev.normalize(txt)) if lang=='zh' else len(txt)
        speed=n/(b-a);speeds.append(speed)
        assert n<=er.SUB_MAX[lang] and b-a>=er.SUB_MIN_DUR and speed<=er.SUB_SPEED[lang],(txt,speed)
    pace=sum(ev.units(ln.say,lang)for ln in by_id.values())*60/total
    assert er.PACE[lang][0]<=pace<=er.PACE[lang][1]
    checks=er.Report();er.check_lang(topic,lang,checks)
    voice_issues=[r for r in checks.rows if r[0]=='必改' and r[1] in ('配音','节奏','画面')]
    assert not voice_issues,voice_issues
    receipt=dict(lang=lang,scope='preview',audio=rel(stream),sha256=digest,duration=total,actual_duration=actual,lufs=lufs,
                 true_peak=peak,transcript=rel(path),transcript_hash=sha(path),caption_cues=len(cues),
                 max_read_speed=round(max(speeds),3),min_caption_s=round(min(b-a for a,b,_ in srt),3),units_per_minute=round(pace,1),
                 images=len(items),chapters=len(chapters),remote_compare=entries,max_error=max(r['err'] for r in entries),
                 metric='CER by syllable' if lang=='zh' else 'WER',unvoiced=[],rate_alerts=voice_issues,
                 scope_note='按试听清单检查当前音轨、静帧与预览字幕。无成片，不评最终编码或锁片。')
    save(out/('listening_'+lang+'.json'),receipt)
    print(lang,total,'AAC',actual,lufs,'LUFS',peak,'dBTP','captions',len(cues),'max error',receipt['max_error'],'peak read speed',receipt['max_read_speed'])
    return directory/'manifest.json',topic/('audio_preview.json' if lang=='zh' else 'audio_preview.en.json')

if __name__=='__main__':
    assert Path.cwd().resolve()==root
    assert er.material_fingerprint(review,topic)==load(review/'roster.json')['materials']
    assert not load(review/'issues.json')['issues'] and (review/'结果.md').is_file()
    r=er.Report();er.check_claims(topic,r);assert r.blockers==0,r.rows
    cost=account()
    files=[verify(lang,cost) for lang in ('zh','en')]
    for lang in ('zh','en'):
        log=out/f'web_check_{lang}.log'
        assert log.is_file() and not log.read_text('utf-8-sig').strip(),log
    if '--publish' in sys.argv:
        for src,dest in files:
            assert sha(dest) in (sha(topic/'_internal/v3'/dest.name),sha(src)),dest
        for src,dest in files:
            tmp=dest.with_suffix('.staged')
            shutil.copyfile(src,tmp)
            assert sha(tmp)==sha(src)
            tmp.replace(dest)
            print('Published',dest.name,sha(dest)[:12])
