from pathlib import Path
import json
import hashlib
import sys

topic = Path(__file__).resolve().parents[1]
root = topic.parents[2]
sys.path[:0] = [str(root / 'tools'), str(root)]
import edu_video as ev
from audio_preview import mix, rel
from tools.media_client import MediaClient
from tools.service_request import RequestLog


def save(dest, obj):
    dest.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf8')


def assemble(lang, review):
    class Edit(ev.Topic):
        def wav(self, lid):
            src=super().wav(lid)
            if lang!='zh' or lid!='l19' or hashlib.sha256(src.read_bytes()).hexdigest()!='f74317df0c2ee794b3128044db62a1c472f9d7fecd7a177b4c0ff0d234544cfe':
                return src
            # The recording said B A B B. Cut one duplicate at two silent boundaries.
            out=topic/'audio/preview/l19_bab.wav'
            if not out.exists():
                import soundfile as sf
                import numpy as np
                x=ev.trimmed(src)
                y=np.concatenate([x[:int(7.0*ev.SR)],x[int(7.309*ev.SR):]])
                sf.write(str(out),y,ev.SR,subtype='PCM_24')
            return out
    t = Edit(topic, lang)
    mute={'zh':'l18','en':'l15'}[lang]
    draft='--draft' in sys.argv and not t.wav(mute).is_file()
    if draft:
        from dataclasses import replace
        class Draft(Edit):
            def segments(self):
                return [replace(s, lines=[line for line in s.lines if line.id!=mute]) for s in super().segments()]
        ev.cmd_timeline(Draft(topic,lang))
    else:
        ev.cmd_timeline(t)
    clock=json.loads(t.timeline_path.read_text('utf8'))
    if draft:
        # An explicit reading pause in the preview mix only. No placeholder speech file.
        following='l%02d'%(int(mute[1:])+1)
        delta=9 if lang=='zh' else 7
        shifted=False
        for seg in clock['segments'].values():
            if shifted:
                seg['offset']=round(seg['offset']+delta,3)
            if following in seg['lines']:
                start=seg['lines'][following][0]
                seg['lines'][mute]=[start,round(start+delta-ev.LINE_GAP,3)]
                for lid,span in seg['lines'].items():
                    if lid>mute:
                        seg['lines'][lid]=[round(x+delta,3) for x in span]
                seg['lines']=dict(sorted(seg['lines'].items()))
                seg['duration']=round(seg['duration']+delta,4)
                shifted=True
        assert shifted
        clock['total']=round(clock['total']+delta,3)
        clock['preview_only_unvoiced']=[mute]
        save(t.timeline_path,clock)
    shots, chapters, items, cues = [], [], [], []
    directory = topic / 'audio/preview' / ('' if lang == 'zh' else 'en')
    directory.mkdir(exist_ok=True, parents=True)
    for s in t.segments():
        seg = clock['segments'][s.id]
        chapters.append(dict(id=s.id, title=s.title, t=seg['offset']))
        for line in s.lines:
            a, b = seg['lines'][line.id]
            a, b = [round(seg['offset'] + x, 3) for x in (a,b)]
            shot = dict(id=line.id, scene=s.id, start=a, duration=round(b-a,3),
                        lines=[dict(start=0, end=round(b-a,3), wav=rel(t.wav(line.id)), text=line.text)])
            if draft and line.id==mute:
                shot.update(lines=[],unvoiced=True)
            shots.append(shot)
            still = topic / '_internal/reviews' / review / 'materials/screen' / lang / f'{s.id}_{line.id}.png'
            if lang=='en' and line.id=='l20':
                still=topic/'_internal/reviews/papers/s5_l20.png'
            assert still.is_file(), still
            items.append(dict(t=a, end=b, title=f'{line.id} · {s.title}', chapter=s.id,
                              image=rel(still), subtitle=line.text, badge=f'{b-a:.1f}s'))
            cues.append(dict(t=a, end=b, who='AI', text=line.text))
    assert len(shots)==24
    cards=json.loads((topic/'package.json').read_text('utf8'))
    for sid,seg in clock['segments'].items():
        if 'card' not in seg:
            continue
        key=seg['card']
        title=cards['title'][lang] if key=='intro' else cards['chapters'][key.split(':')[1]][lang]
        image=topic/'renders/cards'/lang/(key.replace(':','_')+'.png')
        assert image.exists()
        chapter=next((c['id'] for c in chapters if c['t']>seg['offset']),chapters[-1]['id'])
        items.append(dict(t=seg['offset'],end=seg['offset']+seg['duration'],title=title,chapter=chapter,image=rel(image)))
    items.sort(key=lambda x:x['t'])
    for chapter in chapters:
        chapter['t']=min(i['t'] for i in items if i['chapter']==chapter['id'])
    items[0]['t']=chapters[0]['t']=0
    for j,item in enumerate(items):
        item['end']=items[j+1]['t'] if j+1<len(items) else clock['total']
    audio = mix(shots, clock['total'], directory)
    save(directory / 'timeline.json', dict(total=clock['total'], shots=shots, lang=lang))
    ev.write_srt(t,directory / 'preview.srt')
    meta=dict(version=review,title='智能体评测 · Agent Eval' if lang=='zh' else 'Agent Eval',
              tagline='AI 配音试听 · 分镜静帧 · 片头及章节转场留白' if lang=='zh' else 'AI narration with stills and pauses for chapter titles',
              audio=rel(audio), duration=clock['total'], chapters=chapters, items=items, cues=cues,lang=lang,
              languages=[dict(lang='zh',label='中文'),dict(lang='en',label='English')])
    zh = lang == 'zh'
    meta['tagline']=('两组各过了 6 次，你选谁？ · 配音与分镜静帧' if zh else 'Six passes each. Who wins? · Narration and storyboard')
    meta['notes']=(['24 次模拟提交，Python 实跑测试，结果仅用于演示。','第四章横看每一行。至少一次通过和三次全过，谁领先？','标注 Seedance 的三处为特效设计，当前播放静帧。'] if zh else ['24 simulated submissions, evaluated in Python.','Chapter 4 compares at least one pass with three passes in a row.','The three Seedance notes describe planned effects.'])
    meta['notes']=[dict(title='动手验证' if zh else 'Try it yourself',items=meta['notes'])]
    for item in items:
        label=item['title'].split(' ')[0]
        fx={'l07':('第二个输入让两条轨道错位','A second input splits the tracks'),'l10':('错误的入口提前挡住正确补丁','A bad gate blocks a valid patch'),'l17':('从同一份干净代码开始三次尝试','Three independent clean checkouts')}
        if label in fx:
            item['note']=('Seedance 分镜设想 · ' if zh else 'Seedance concept · ')+fx[label][0 if zh else 1]
    if draft:
        meta['preview_only_unvoiced']=[mute]
        meta['tagline']+=(' · 第五段执行轨迹处 9 秒只读字幕，待补配音' if zh else ' · Read the all-three slide for 7s. Voice pending.')
        next(i for i in items if i['title'].startswith(mute+' '))['note']='本句暂缺旁白，请读字幕' if zh else 'Voice pending. Read the subtitles.'
    save(topic / ('audio_preview.json' if lang=='zh' else 'audio_preview.en.json'),meta)
    print(lang, rel(audio), clock['total'], flush=True)


def transcribe(lang):
    folder=topic / 'audio/preview' / ('' if lang=='zh' else 'en')
    src=folder / 'preview.m4a'
    sha=hashlib.sha256(src.read_bytes()).hexdigest()
    target=folder / f'transcript_{sha[:12]}.json'
    if not target.exists():
        args=['transcribe','--audio',str(src),'--out',str(target),'--authorization',
              '教学视频 Agent Eval 整期 AI 旁白经媒体服务远程转写，核对实际发音与漏字']
        client=MediaClient()
        RequestLog(topic).invoke('media_generation_service','creation transcribe',dict(argv=args,source_sha256=sha),
                                  lambda:client.provider_cli('creation',args))
    raw=json.loads(target.read_text('utf8'))
    assert raw['source_sha256']==sha and raw['http_status']==200
    words=raw['actual_transcription']['words']
    t=ev.Topic(topic,lang)
    check={}
    for s in t.segments():
        seg=json.loads(t.timeline_path.read_text('utf8'))['segments'][s.id]
        for line in s.lines:
            a,b=[seg['offset']+x for x in seg['lines'][line.id]]
            heard=''.join(w['text'] for w in words if a-.15 <= (float(w['start'])+float(w['end']))/2 <= b+.15)
            check[line.id]=dict(expected=line.say,heard=heard)
            print(line.id, heard)
    save(folder/'compare.json',check)


if __name__=='__main__':
    if sys.argv[1]=='assemble':
        assemble(sys.argv[2],sys.argv[3])
    elif sys.argv[1]=='transcribe':
        transcribe(sys.argv[2])
