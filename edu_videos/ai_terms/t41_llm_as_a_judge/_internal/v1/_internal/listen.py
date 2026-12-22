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
    class MixTopic(ev.Topic):
        def wav(self, lid):
            src=super().wav(lid)
            if lang!='en' or lid!='l09' or hashlib.sha256(src.read_bytes()).hexdigest()!='c9759b4ee0b843ee5e94c1030654284ae01b525abbac9ca0d1633613e8443de8':
                return src
            # Keep the complete word investigating. Cut the repeated last two syllables.
            out=topic/'audio/preview/en/l09_cut.wav'
            if not out.exists():
                import numpy as np
                import soundfile as sf
                x=ev.trimmed(src)
                y=np.concatenate([x[:int(7.53*ev.SR)],x[int(8.095*ev.SR):]])
                sf.write(str(out),y,ev.SR,subtype='PCM_24')
            return out
    t=MixTopic(topic,lang)
    ev.cmd_timeline(t)
    clock=json.loads(t.timeline_path.read_text('utf8'))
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
            shots.append(shot)
            still = topic / '_internal/reviews' / review / 'materials/screen' / lang / f'{s.id}_{line.id}.png'
            assert still.is_file(), still
            items.append(dict(t=a, end=b, title=f'{line.id} · {s.title}', chapter=s.id,
                              image=rel(still), subtitle=line.text, badge=f'{b-a:.1f}s'))
            cues.append(dict(t=a, end=b, who='AI', text=line.text))
    assert len(shots)==20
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
    meta=dict(version=review,title='大模型当裁判 · LLM as a Judge' if lang=='zh' else 'LLM as a Judge',
              tagline='AI 配音试听 · 分镜静帧 · 片头及章节转场留白' if lang=='zh' else 'AI narration with stills and pauses for chapter titles',
              audio=rel(audio), duration=clock['total'], chapters=chapters, items=items, cues=cues,lang=lang,
              languages=[dict(lang='zh',label='中文'),dict(lang='en',label='English')])
    zh = lang == 'zh'
    meta['tagline']='九成一致，为什么还会漏掉所有错？ · AI 旁白与分镜静帧' if zh else '90% agreement, every error missed · AI narration with stills'
    meta['notes']=[dict(title='动手验证' if zh else 'Try it yourself', items=[
        '第四章的 100 个标签是教学模拟，试着只看人工标错的十条。' if zh else 'Chapter 4 uses 100 synthetic labels. Inspect the ten flagged cases separately.',
        '第五章 65% 来自 MT-Bench 表 2，衡量换序一致性。' if zh else 'The 65% in chapter 5 measures order consistency in MT-Bench, Table 2.',
        '两处拟用 Seedance，尚未生成动态视频。' if zh else 'Two Seedance shots are planned. This preview uses stills.'
    ])]
    for item in items:
        fx={'l01':('回滚时序与证据','A rollback and its timing'),'l14':('对调两份通报的位置','Reversing the two drafts')}
        key=item['title'].split(' ')[0]
        if key in fx:item['note']=('Seedance 设计 · ' if zh else 'Seedance concept · ')+fx[key][0 if zh else 1]
    save(topic / ('audio_preview.json' if lang=='zh' else 'audio_preview.en.json'),meta)
    print(lang, rel(audio), clock['total'], flush=True)


def transcribe(lang):
    folder=topic / 'audio/preview' / ('' if lang=='zh' else 'en')
    src=folder / 'preview.m4a'
    sha=hashlib.sha256(src.read_bytes()).hexdigest()
    target=folder / f'transcript_{sha[:12]}.json'
    if not target.exists():
        args=['transcribe','--audio',str(src),'--out',str(target),'--authorization',
              '教学视频 LLM as a Judge 整期 AI 旁白经媒体服务远程转写，核对实际发音与漏字']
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
