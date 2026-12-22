from pathlib import Path
from difflib import SequenceMatcher
import json
import re
import sys
from PIL import ImageFont
import numpy as np

topic=Path(__file__).resolve().parents[1]
root=topic.parents[2]
sys.path[:0]=[str(root/'tools'),str(root)]
from tools.edu_video import Topic,chunks,srt_time
from tools.subtitle_style import SubtitleStyle

splits={'zh': {2: '每题给你三份补丁/只要有一份能用，你就能挑出来，/那我选甲/要是比哪家能在更多题上连过三次，/我选乙', 3: '怎么会正好反过来？/先看一份补丁/这个助手能自己/读代码、改文件、跑测试/这样的 AI 助手叫智能体', 4: '给它一个能重跑的任务，/记下它做了什么/再按用户的要求验收/这就是智能体评测/英文叫 Agent Eval/咱们从一个会骗人的绿勾说起', 11: '所以，打分程序写好了，我得先试试它/就拿刚才那道去重题来说/换个写法也能保留原来的顺序，/那就该过/偷偷排了序的那份，就得拦住', 13: '一共四道题，每题三次/横着看，每行是一道题/甲每道题至少对一次，/乙有两道题三次全错', 18: '把它读了哪些文件、/改了哪几行、跑了哪些测试/按顺序串起来，就是一条执行轨迹/英文叫 Trace', 21: '要给自己的项目做评测/先翻几条真实的失败记录，/去掉隐私信息/每条写一句，用户想要什么/实际又发生了什么', 23: '比如，用户明确要求排序，它就该排/用户只要求去重、保留原顺序，/它就不能排/把这两题放进回归测试，再留几道新题/上线前才打开', 24: '下次有人跟你说，/这批题，每道都试了三次/每道都至少过了一次/你就问一句，/谁来替用户挑出能用的那份？'}, 'en': {9: 'It can. When OpenAI reviewed/a coding benchmark/they found a task about using/Python type hints/to generate diagrams.', 10: 'The task never specified a name/for an internal function./But the test imported it by name./Pick a different name and/a working solution/could fail/before the test even runs.', 11: 'So I test the code/that scores the patches, too./Take our tag example./A different fix that keeps/the original order should pass./The patch that sorts the tags/should fail.', 12: 'Now we can score our two contenders./We prepared twelve simulated patches/for each and/ran actual Python tests on them./That’s where our opening/scores came from.', 13: 'Four tasks, three attempts each./Read across each row./A got every task right at least once./B missed two tasks/on all three attempts.', 14: 'Give the agent a point for each task/where at least one patch passes./That’s four points for A and two for B./If we can reliably/pick a passing patch, A wins.', 20: 'We could ask the agent to/find a counterexample/to its own fix before submitting it./Change just that instruction./Run both versions several times./Until we test it/we don’t know if it helps.', 23: 'If the user asks for sorted tags,/sort them./If they ask to remove duplicates/and preserve order, don’t sort./Run both tests on every change./Save some fresh tasks for release day.', 24: 'Next time someone says/“We gave it three tries on each task/and it got every one right/at least once,”/ask them this./Who picks a working patch/for the user?'}}

def plain(s):
    return re.sub(r'[^\w]','',s.lower().replace('τ','tau'))

def captions(lang):
    t=Topic(topic,lang)
    folder=topic/'audio/preview'/('' if lang=='zh' else 'en')
    timeline=json.loads(t.timeline_path.read_text('utf8'))
    style=SubtitleStyle()
    font=ImageFont.truetype(str(root/'.cache/fonts/misans/MiSans-Regular.ttf'),int(style.font_px(lang,1920,1080)))
    words=[]
    if not timeline.get('estimated'):
        import hashlib
        digest=hashlib.sha256((folder/'preview.m4a').read_bytes()).hexdigest()
        path=folder/f'transcript_{digest[:12]}.json'
        if path.exists():
            raw=json.loads(path.read_text('utf8'))
            assert raw['source_sha256']==digest and raw['http_status']==200
            words=raw['actual_transcription']['words']
    cues=[]
    for scene in t.segments():
        seg=timeline['segments'][scene.id]
        for line in scene.lines:
            start,end=[x+seg['offset'] for x in seg['lines'][line.id]]
            override=splits[lang].get(int(line.id[1:]))
            parts=override.split('/') if override else chunks(line.text,lang)
            expected=plain(line.text)
            assert plain(''.join(parts))==expected,(line.id,line.text,parts)
            actual=''
            times=[]
            for w in words:
                a,b=w['start'],w['end']
                if start-.15<=(a+b)/2<end+.15:
                    term=plain(w['text'])
                    actual+=term
                    times.extend(np.linspace(a,b,len(term),endpoint=False))
            anchors={0:start,len(expected):end}
            for m in SequenceMatcher(None,expected,actual,autojunk=False).get_matching_blocks():
                for j in range(m.size):
                    if m.a+j>0 and start<times[m.b+j]<end:
                        anchors[m.a+j]=times[m.b+j]
            points=sorted(anchors)
            edges=np.cumsum([0]+[len(plain(x)) for x in parts])
            stamps=np.interp(edges,points,[anchors[i] for i in points])
            for i in range(1,len(parts)):
                stamps[i]=min(end-.8*(len(parts)-i),max(stamps[i-1]+.8,stamps[i]))
            for a,b,x in zip(stamps,stamps[1:],parts):
                cues.append(dict(t=round(float(a),3),end=round(float(b),3),text=x,who=''))
    wide=[c['text'] for c in cues if font.getlength(c['text'])>1660]
    print(lang,'remote' if words else 'estimated',len(cues),'max-width',max(round(font.getlength(c['text'])) for c in cues),'overflow',wide)
    if timeline.get('estimated'):return
    assert not wide
    assert all(c['end']>c['t'] and (i==0 or cues[i-1]['end']<=c['t']) for i,c in enumerate(cues))
    (folder/'preview.srt').write_text('\n'.join(f"{i}\n{srt_time(c['t'])} --> {srt_time(c['end'])}\n{c['text']}\n" for i,c in enumerate(cues,1)),encoding='utf8')
    page=topic/('audio_preview.json' if lang=='zh' else 'audio_preview.en.json')
    preview=json.loads(page.read_text('utf8'))
    preview['cues']=cues
    page.write_text(json.dumps(preview,ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':
    for lang in sys.argv[1:] or ('zh','en'):
        captions(lang)
