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

splits={'zh': {1: '明明只有两个人登录，/报表上却写着三个人/负责审代码的 AI 留了句评论/逻辑正确，建议把表名写得更清楚/这样的评审，你给几分？', 2: '假设你在开发这款代码助手/每改一次提示词，你都想知道/上次没讲清楚的错误，/这回有多少讲明白了？/要靠同事来评，每改一次/就得重读几百条评论', 7: '代码里这句 SQL 用的是 count 星号/它数的是行/咱们跑一下，结果是三/把它改成按用户编号去重再数，/结果就是二', 8: '你可能会问，写个单元测试/断言结果等于二，不就完了吗？/对，要验证这段查询/在这组数据上算得对不对/这就够了', 10: '假设你只问裁判，/这条评论写得怎么样？/满分十分，你给几分？/裁判可能觉得改表名的建议很具体/给了八分/可助手却说逻辑正确，/根本没发现这个错误', 12: '材料齐了，还得说清楚怎样才算通过/这套评分标准，英文叫 Rubric/咱们只查这条评论/有没有解释清楚这个错误', 13: '怎么才算解释清楚？/得说到同一个人登录多次，/会被重复计算/还得指出这会让人数偏高/少了哪一点，这一项都不通过', 14: '拿开头那条评论试试/让裁判先说过没过，/再引一句评论里的原话/说说为什么/比如，不通过/助手说，逻辑正确/它没指出小林被算了两次/也没说人数多算了一个', 17: '第二条，小林登录两次/你就把他算成了两个人，/人数多算了一个/这回没说去重，代码给拦了/可这条评论把问题讲明白了/裁判就该让它通过', 19: '让工程师和模型看同样的材料，各自判/工程师之间有分歧/就对照需求和测试结果讨论/等工程师意见一致了/再把模型的判定/跟他们的结论逐条对一对/模型放过了几条坏评论？/又错拦了几条好评论？', 20: '误判率能接受了/再让新旧两个版本的助手审同一批代码/单元测试查的是，/三行记录算出了几个人/用同一个裁判评两版评论，看的就是/谁把多算一个人的原因讲清楚了'}, 'en': {1: 'Two people logged in./The dashboard says three./Your AI code reviewer/left this comment./“The logic is correct./Consider a clearer table name.”/How would you grade that review?', 3: 'You could ask another/large language model/to evaluate each comment/against criteria you set./That’s what people mean/by LLM as a judge.', 4: 'Your teammate would/open the ticket first./If the judge sees only the comment/can it tell what/the dashboard should count?', 8: 'So why not just write a unit test/and assert that the result/equals two?/You can./That tells us whether the query/gets this example right.', 9: 'But we’re building the code assistant./We want to know if its review/explains to the developer why/the dashboard counted/too many people.', 11: 'How can we help the judge/spot that mistake?/Show it the ticket/and the original query./Let it see the three login records/and the actual test results./Then give it the assistant’s comment.', 15: 'Even a simple keyword check/gets this one right./I wrote a line of code/that passes any review/containing the word “deduplicate.”/Our first comment never mentions it/so it fails./How could we fool this check?', 16: 'Keep the SQL/and change the comment./“No need to deduplicate these logins./The user count is correct.”/The code sees/“deduplicate” and passes the comment./It missed the word “no.”', 18: 'If you tune your judge/on these examples/and then test it on them/the results can look too good./Set aside fresh code and comments/before you start tuning.', 13: 'What would a good explanation cover?/It should say that someone/who logs in twice/gets counted twice/and that this inflates the user count./Leave out either point/and the review fails this check.', 14: 'Let’s ask for a verdict/and a quote to back it up./For the first comment/we’d expect something like this./Fail./The assistant said/“The logic is correct.”/It never mentioned that Lin/was counted twice/or that the total was one too high.', 19: 'Have engineers and the judge/grade the same material/independently./If engineers disagree/have them check the ticket/and test results together/until they agree./Compare their verdicts/with the judge’s./How many poor reviews got through?/How many good ones were rejected?', 20: 'Once the error rates are acceptable/have both versions of your assistant/review the same code./A unit test checks/how many people the query counts./Use the same judge on both reviews/to see which one explains/where that extra person came from.'}}

def plain(s):
    return re.sub(r'[^\w]','',s.lower())

def captions(lang):
    t=Topic(topic,lang)
    folder=topic/'audio/preview_sql'/('' if lang=='zh' else 'en')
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
