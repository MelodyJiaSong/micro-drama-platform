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

splits={'zh': {5: '就拿刚才的通报来说/给裁判看原始记录，/再给它看助手写的通报/还差一样东西/你打算让它怎么判？', 6: '假设你只说，满分十分，/给这段话打个分/它给了八分/你怎么知道，这八分是夸文笔好/还是说事实都核对过了？', 9: '回到开头那条通报/让裁判摘出两边的原话/记录里写的是，故障原因还在查/通报里却说，已经确认/这样你就能复核，/它为什么判这条不通过', 10: '裁判说不通过，/这条通报就一定得退回去吗？/你写的是评分标准，/裁判给的是判定结果/至于要不要退给值班员复核/得看你的程序怎么设', 11: '那怎么知道裁判靠不靠谱？/咱们做个小实验/假设有一百条通报，/人工看完，九十条合格/十条有问题', 12: '我用一行代码，/做了个只会说通过的假裁判/猜猜看，它跟人工的判断/有多少次是一致的？', 13: '九十次。可人工挑出来的十条，/它放过了几条？/整整十条/十除以十，漏判率百分之百', 14: '要是请模型挑一份更好的通报呢？/头一回把甲放前面，第二回把乙放前面/要是它总挑排在前面的/那它头一回选的就是甲，/第二回选的就是乙', 15: '有个团队试过/他们用的是当时的 GPT-4/提示词就用团队默认的那套/他们把相似的回答两两配对，/调个顺序再评/只有百分之六十五的情况下，/两次结果一样', 17: '你要在项目里试试/可以先找几条以前写错的通报/把敏感信息去掉/请懂业务的同事各自判一遍，写下理由/看看大家在哪儿意见不一，/再改评分标准'}, 'en': {1: 'You’re on call./After a rollback/the error rate drops from eight/percent to one percent./The team is still/investigating the cause.', 2: 'Your assistant gets/both numbers right, then adds/“We’ve confirmed that the new release/caused the incident.”/Would you send that?', 4: 'You can ask a large language/model to evaluate an answer/against criteria you give it./That’s what people mean/by LLM as a judge.', 6: 'Say you just ask for a score./You get eight out of ten./Does that mean the writing is good?/Or did the judge/actually check the facts?', 8: 'Compare two drafts./“The error rate fell after the rollback.”/That just tells us/what happened when. It passes./“The new release caused/the incident.” That blames the release/before we have the evidence. It fails.', 9: 'Go back to the original draft./Ask the judge to quote both texts./The notes say “still investigating.”/The draft says “We’ve confirmed.”/Now you can/check why the judge failed that draft.', 12: 'I wrote a one-line stand-in/for the judge./It passes everything./How often do you think it agrees/with the human reviewer?', 15: 'One research team tried this with pairs/of very similar answers./They used GPT-4/with their default prompt./When they swapped the answers/the judgments stayed consistent/just sixty-five percent of the time.', 18: 'Set aside fresh examples/you didn’t use to refine the rules./Have people and the model/grade them independently./How many bad answers/slipped through?/How many good ones got blocked?'}}

def plain(s):
    return re.sub(r'[^\w]','',s.lower().replace('8%','百分之八').replace('1%','百分之一'))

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
        elif lang=='zh' and (folder/'alignment.json').exists():
            a=json.loads((folder/'alignment.json').read_text('utf8'))
            assert a['mix_sha256']==digest
            words=a['words']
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
