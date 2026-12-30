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


def sql_pickup(t,lid):
    import soundfile as sf
    import numpy as np
    base=ev.trimmed(t.wav(lid)).copy()
    src=ev.trimmed(t.wav('l07'))
    sr=ev.SR
    piece=src[int(.84*sr):int(1.322*sr)].copy()
    start=int((.46 if lid=="l16" else 2.80)*sr)
    n=int(.012*sr)
    piece[:n]*=np.linspace(0,1,n)
    piece[-int(.045*sr):]*=np.linspace(1,0,int(.045*sr))
    base[start:start+n]*=np.linspace(1,0,n)
    base[start+n:int((1.07 if lid=="l16" else 3.236)*sr)]=0
    base[start:start+len(piece)]+=piece
    f=t.dir/'audio/preview_sql'/(lid+'_pickup.wav')
    sf.write(str(f),base,sr,subtype="PCM_24")
    return f

def assemble(lang, review):
    t=ev.Topic(topic,lang)
    ev.cmd_timeline(t)
    clock=json.loads(t.timeline_path.read_text('utf8'))
    shots, chapters, items, cues = [], [], [], []
    directory = topic / 'audio/preview_sql' / ('' if lang == 'zh' else 'en')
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
    if lang=='zh':
        for shot in shots:
            if shot['id'] in ('l11','l16'):
                shot['lines'][0]['wav']=rel(sql_pickup(t,shot['id']))
    audio = mix(shots, clock['total'], directory)
    save(directory / 'timeline.json', dict(total=clock['total'], shots=shots, lang=lang))
    ev.write_srt(t,directory / 'preview.srt')
    meta=dict(version=review,title='大模型当裁判 · LLM as a Judge' if lang=='zh' else 'LLM as a Judge',
              tagline='AI 配音试听 · 分镜静帧 · 片头及章节转场留白' if lang=='zh' else 'AI narration with stills and pauses for chapter titles',
              audio=rel(audio), duration=clock['total'], chapters=chapters, items=items, cues=cues,lang=lang,
              languages=[dict(lang='zh',label='中文'),dict(lang='en',label='English')])
    zh = lang == 'zh'
    meta['tagline']='SQL 代码评审 · 谁来评 AI · AI 旁白与分镜静帧' if zh else 'SQL code review · AI narration and stills'
    meta['notes']=[dict(title='三次登录，两个人' if zh else 'Three logins, two people',items=[
        'SQL 执行结果来自 SQLite。八分及预期判定是演示。' if zh else 'SQL ran in SQLite. The score and verdicts are examples.',
        '关键词检查用 Python 实跑。两处 Seedance 镜头尚未生成。' if zh else 'The keyword test ran in Python. Two Seedance inserts are planned.'])]
    for item in items:
        fx={'l06':('三次登录，两个人','Three logins, two users'),'l17':('同一个人被算成了两个','One person counted twice')}
        key=item['title'].split(' ')[0]
        if key in fx:item['note']=('Seedance 设计 · ' if zh else 'Seedance concept · ')+fx[key][0 if zh else 1]
    save(topic / ('audio_preview.json' if lang=='zh' else 'audio_preview.en.json'),meta)
    print(lang, rel(audio), clock['total'], flush=True)


def transcribe(lang):
    folder=topic / 'audio/preview_sql' / ('' if lang=='zh' else 'en')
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
