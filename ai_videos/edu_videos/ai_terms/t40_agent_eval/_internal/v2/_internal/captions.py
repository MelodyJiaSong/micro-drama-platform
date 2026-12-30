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

splits={'zh':{
6:'先看日历对不对/咱们把原来的日历复制一份/在副本里/只把编号是十七的那场会挪到三点/助手跑完/整份日历都得跟副本一样/多一场也算错',
2:'你让助手把周五的项目会/从两点挪到三点/还特意说了别通知任何人/现在，所有人的手机都响了',
5:'先搭个假的日历服务/通知只写进测试日志/每次开跑前/都恢复同一份日历/清空这次用的日志',
13:'那每跑完一次/怎么判断它做对了没？/拿一个叫 τ-bench 的测试来说/另一个 AI 扮演顾客/聊完后，有一项检查/就是看数据库里的结果/跟预期是否一致',
14:'回到咱们的日历/第二次为什么发了通知？/把用户请求、工具调用/和返回结果串起来/就是执行轨迹/英文叫 Trace',
15:'看接口收到的参数/只有会议编号和新时间/通知开关没传/咱们的模拟接口/就按默认值，发了通知',
19:'这两道题里/用户都明确说了要不要通知/把这个选择传给接口/再跑一遍/现在两道都过了',
21:'你手上有没有一条失败记录？/先删掉个人信息/当时是什么情况？/用户想让它做什么？/做到什么程度才算过？/把这几点写下来/再拿一次成功、一次失败的结果/看程序能不能判对'},
'en':{
4:'How do we test the agent?/First we agree/on what counts as success./Then we give it the same task/a few times in a test environment/and judge each run/by the same rules./That’s an agent eval.',
6:'What should the calendar look like?/Copy the original and move/meeting seventeen to three/in that copy./The agent’s final calendar/must match it./Even one extra meeting fails.',
10:'First run, the meeting stays at two./No alerts./Second run, it moves to three,/but alerts go out./Third run, it moves to three/with no alerts.',
15:'The API got a meeting ID/and a new time./The notification setting/was missing./Our fake API sends alerts/by default.',
16:'What if the agent explicitly/turned alerts off/and one still went out?/Test the tool in isolation/with those same arguments/before you touch the prompt.',
18:'Now ask it to notify both attendees./The send log should show/one alert each./The old version gets that right,/but the new one sends nothing./They both score one out of two.',
23:'Turn past failures into tests/that run whenever/you change the code./Save a few typical tasks/for the final check before you ship./Leave those out/while you’re tuning the agent.'}}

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
