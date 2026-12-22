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

splits={
'zh':{
2:'可你打开日历一看/周五那场会，还是下午两点',
4:'怎么知道它靠不靠谱？/咱们先说好，怎样算改对了/让它试几次/每次都查一查，做到了没有/这就叫智能体评测/英文叫 Agent Eval',
11:'只看回复，三次全过/真去查日历和发送记录/就剩第三次能过了',
17:'第二次怎么发了通知？/看看助手给日历下的指令/根本没说要不要发/这个模拟日历有个特点/你不特意关掉通知/它就会自动发出去',
20:'还得留几道题，调试时先别用/最后用它们验收/看看换了新题还管不管用/再决定要不要更新',
22:'先让它把会挪到空着的时段/要是三点有别的安排呢？/这道题，咱们要求它先问你还挪不挪/再试一次，叮嘱它挪时间的时候/别取消任何会议',
24:'刚才咱们查了日历和通知/要是你说，帮我写封邮件/存成草稿，千万别发/你会去哪儿查？/先看草稿写了什么，收件人是谁/再查发送记录，确认没发出去'},
'en':{
1:'You ask your AI,/“Move Friday’s two p.m./project meeting to three./Don’t notify anyone.”/It says, “Done.”',
3:'This kind of assistant/can figure out what to do next/and use your calendar to do it./That’s an AI agent.',
4:'How do you know/it actually did the job?/Decide what counts as success./Give it a few tries/and check what changed each time./That test is an agent eval.',
7:'Compare the calendar/before and after,/then check the notification log./If a notification went out,/that’s a fail,/even if the agent recalled it.',
8:'The agent could search/for the meeting./If it already knows the meeting ID,/it can use that to make the change./If we insist on a search,/we’d mark that second approach/wrong even though it works.',
10:'First try, nothing changes./No alerts./Second try, it moves the meeting/to three but sends an alert./Third try, the meeting moves/to three and no alert goes out.',
11:'If we grade the replies,/all three pass./Check the calendar/and the notification log,/and only the third one passes.',
13:'How do researchers check?/In a test called τ-bench,/an AI played the customer./After each chat,/researchers checked whether/the database records matched/what they expected.',
14:'Back on our calendar,/the second try looks fine/until you check the log./A simple program/can check both for us.',
15:'What if we also want to know/how clearly the agent explained/what it did?/People and an AI/can rate the same replies./Where they disagree,/clarify the rules and try again.',
16:'An average score can hide trouble./Count unwanted alerts separately/so a friendly reply can’t make up/for sending one.',
17:'Why did that alert go out/on the second try?/Look at what the agent/asked the calendar to do./Our test calendar sends alerts/unless you switch them off./The agent never told it/to turn them off.',
18:'Let’s change just one thing./This time, the agent tells/the calendar to turn alerts off/for this update.',
19:'Let’s try each version/a few times with the same setup./Then ask it to notify everyone./Does it still send alerts/when we want it to?',
22:'For the calendar, try moving/the meeting to an open slot./What if three’s already taken?/We want the agent to ask/before moving anything./Next, ask it to reschedule/without cancelling any meetings.',
23:'Write down how the old version did./Find out why it missed something,/change one thing,/then try the same practice tasks/again. If you catch a new mistake,/make that a test too.'}
}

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
