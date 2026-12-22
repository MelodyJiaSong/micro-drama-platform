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
    t = ev.Topic(topic, lang)
    # A stalled opening request must not be resubmitted. Use the text board
    # as an explicitly labelled, preview-only card while the job is pending.
    pending = lang=='zh' and not t.wav('l01').exists() and '--opening-card' in sys.argv
    if pending:
        from dataclasses import replace
        class CardFirst(ev.Topic):
            def segments(self):
                segs=super().segments()
                segs[0]=replace(segs[0],lines=segs[0].lines[1:])
                return segs
        ev.cmd_timeline(CardFirst(topic,lang))
    else:
        ev.cmd_timeline(t)
    clock = json.loads(t.timeline_path.read_text('utf8'))
    if pending:
        shift=7.0
        first=clock['segments']['s1']
        first['lines']={lid:[round(t+shift,3) for t in span] for lid,span in first['lines'].items()}
        first['lines']['l01']=[.3,6.9]
        first['duration']=round(first['duration']+shift,4)
        for sid,seg in clock['segments'].items():
            if sid!='s1':
                seg['offset']=round(seg['offset']+shift,3)
        clock['total']=round(clock['total']+shift,3)
        clock['preview_only_unvoiced']=['l01']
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
            if pending and line.id=='l01':
                shot.update(lines=[],unvoiced=True)
            shots.append(shot)
            still = topic / '_internal/reviews' / review / 'materials/screen' / lang / f'{s.id}_{line.id}.png'
            if line.id in {'l02','l05','l15'}:
                still=topic/'renders/fx-boards'/f'{lang}_{int(line.id[1:])}.png'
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
    meta['tagline']='工程师版 · AI 旁白与分镜试听 · 三处拟用 Seedance，尚未出片' if zh else 'Developer edition · AI voice and stills · Three planned effects, not yet filmed'
    if pending:
        meta['tagline']='工程师试听 · 前 7 秒为无声问题卡，首句配音仍在处理 · 其余 23 句有声'
        items[0]['note']='本句配音待回收。先读问题卡，下一镜开始听。'
        meta['preview_only_unvoiced']=['l01']
    directions = {
        'l02': ('日历更新，信号分成两路，两部手机同时亮起。', 'The calendar updates. Two phones light up as the signal branches.'),
        'l05': ('归档旧测试记录，新一轮从初始快照和空日志开始。', 'Archive the old run. Start from a clean snapshot and empty log.'),
        'l15': ('第三个参数位空置，模拟接口采用默认值，两条发送事件落入日志。', 'The third argument is absent. The fake API defaults to sending, creating two log entries.'),
    }
    for item in items:
        label=item['title'].split(' ')[0]
        if label in directions:
            item['note']=('拟用 Seedance · ' if zh else 'Planned Seedance shot · ')+directions[label][0 if zh else 1]
    meta['notes']=[dict(title='动手验证' if zh else 'Try it yourself',items=[
      '同三条模拟记录，检查回复、日历、日历加日志，分别通过 3、2、1 条。' if zh else 'On the same three fixtures, checking replies, calendar state and both state and logs gives 3, 2 and 1 passes.',
      '把通知一律关掉，旧版和新版都只通过一题。试着把日志里的 B 换成 C，人数没变，收件人断言还会通过吗？' if zh else 'Forcing alerts off swaps one failure for another. If you replace B with C in the send log, does your recipient check fail even though the count stays the same?',
      '这是评分器和传参代码的测试。没有测量真实模型成功率。' if zh else 'These are tests of the grader and adapter. They do not measure model performance.'
    ])]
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
