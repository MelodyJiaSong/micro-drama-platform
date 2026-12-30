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

splits={'zh': {1: '假设你带着一个客服团队/每天有一万条客服回复要检查/交给老员工，他知道/哪些话不能随便承诺/可他一天看得完吗？', 2: '用大语言模型，就可以写个程序/把回复分批交给它审/这样能省下人力/当然，调用模型也要花钱/让模型评价回答，就叫大模型当裁判/英文叫 LLM as a Judge', 6: '先看老员工手里这笔订单/顾客说，帮我取消订单/客服准备这样回/您好，您的订单已经取消了', 7: '给模型的提示词，你可能会这么写/请给这条客服回复打个分，满分十分/假设模型给了九分/理由是态度礼貌，回答直接', 8: '老员工却说，这句不能发/他调出了/客服写下这句回复时的订单记录/上面写着，取消申请已提交/等待商家确认', 9: '提交的是申请/这家店规定/商家点了确认，订单才算取消/顾客一听订单已经取消/可能就去别家又下了一单', 11: '咱们把提示词改一改/把顾客的请求、客服的回复/还有写回复时的订单记录/一起交给模型/别忘了/老员工知道的店规也得写进去', 13: '这次只查一件事/订单还在等确认，客服却说已经取消了/就判不通过/要是明确说申请已提交/还得等商家确认/这一项就通过', 15: '就算这回判对了/能放心让它审一万条吗？/我写了行代码/只要回复里有取消两个字/就一律拦下/刚才那条，它也能拦住', 16: '咱们把订单记录原样留着/换两句回复考考模型/第一句，您的取消申请已提交/还在等商家确认/这句应该通过/可那行代码一看到取消两个字/就给拦了', 18: '要是咱们拿这两句调过提示词/再拿原题考/就容易高估模型/怎么考才公平？/专门留一批回复/定标准、改提示词时都别碰/让同事和模型拿到一样的材料/各判各的', 19: '同事之间有分歧/先对着店规和记录核实/缺了记录，就先去查/等大家有了结论/再看模型放过了多少条乱承诺的回复/又拦错了多少条好回复', 20: '回到那一万条回复/我会先让模型挑出可疑的，交给人复核/它放过的，也得抽查/万一它把申请取消当成已经取消/同一种错，就可能一连犯上百次'}, 'en': {2: 'A large language model can/review replies in batches./This saves staff time/though model calls cost money too./When you ask a model/to grade an answer/you’re using it as a judge./That’s what people mean/by LLM as a judge.', 3: 'But how does your best rep know/whether a reply is accurate?/They pull up the order./If your program sends/the model only the reply/how can it check/what really happened?', 4: 'Your rep has worked here for years./They know which promises could/get the store into trouble./How would a model know/what matters to you/if you just asked for/a quality check?', 5: 'Before I hand this job to a model/I’d ask the rep/to walk me through one review./What do they look up?/Why would they stop/a reply from going out?/That’s what we need/to teach the model.', 6: 'Here’s an order/on our reviewer’s screen./The customer asks/“Please cancel my order.”/Support drafts a reply./“Hi, your order has been canceled.”', 8: 'Our reviewer says, “Hang on./Don’t send that.”/They check the order record/from when the reply was written./It says, “Cancellation requested./Waiting for the seller to confirm.”', 11: 'Let’s try a better prompt./Give the model/the customer’s message, the draft/and the order record/from when the draft was written./Include the store policy/the reviewer already knows.', 13: 'We’ll check just one thing./If the seller hasn’t confirmed yet/fail any reply that says/the order is canceled./Pass a reply that says/the request went through/and confirmation is still pending.', 14: 'Ask for a verdict and quotes/from the order record and the draft./Here’s what we’d expect. Fail./The record says/“Waiting for the seller to confirm.”/The draft says/“your order has been canceled.”/Now you can check the decision.', 15: 'Even if it gets this one right/would you trust it/with ten thousand replies?/I wrote a line of code that blocks/any reply containing the text/“cancel.” It catches this one too.', 16: 'Keep the order record the same/and test the model/with two new replies. First/“We’ve submitted/your cancellation request./We’re still waiting/for the seller to confirm.”/That should pass./The code blocks it because it finds/“cancel” inside “cancellation.”', 17: 'Second, “We’ve already/voided your order.”/The code lets it through./But if I told you that/you’d think the job was done./The model needs to flag this reply/and let the first one through.', 19: 'If reviewers disagree/check the policy and records together./Track down any missing information./Once the reviewers agree/count how many false promises/the model missed/and how many good replies/it blocked.'}}

def plain(s):
    return re.sub(r'[^\w]','',s.lower())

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
