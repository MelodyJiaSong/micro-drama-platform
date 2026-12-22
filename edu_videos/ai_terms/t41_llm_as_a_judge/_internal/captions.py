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
from tools.edu_video import Topic,chunks,srt_time,normalize
from tools.edu_review import SUB_SPEED, SUB_MIN_DUR
from tools.subtitle_style import SubtitleStyle

splits=json.loads((topic/'_internal/breaks.json').read_text('utf8'))

def plain(s):
    return re.sub(r'[^\w]','',s.lower())

def captions(lang):
    t=Topic(topic,lang)
    folder=topic/'audio/preview_engineering'/('' if lang=='zh' else 'en')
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
            override=splits[lang].get(line.id)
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
            # Use actual word onsets while reserving enough time to read each cue.
            sizes=[len(normalize(x)) if lang=='zh' else len(x) for x in parts]
            minimum=np.array([max(SUB_MIN_DUR+.04,n/SUB_SPEED[lang]+.008) for n in sizes])
            assert minimum.sum()<=end-start, (line.id,minimum.sum(),end-start)
            latest=end-np.cumsum(minimum[::-1])[::-1]
            for i in range(1,len(parts)):
                stamps[i]=min(latest[i],max(stamps[i-1]+minimum[i-1],stamps[i]))
            for a,b,x in zip(stamps,stamps[1:],parts):
                cues.append(dict(t=round(float(a),3),end=round(float(b),3),text=x,who=''))
    wide=[c['text'] for c in cues if font.getlength(c['text'])>1660]
    print(lang,'remote' if words else 'estimated',len(cues),'max-width',max(round(font.getlength(c['text'])) for c in cues),'overflow',wide)
    if timeline.get('estimated'):return
    assert words, 'Missing matching remote word transcript'
    assert not wide
    assert all(c['end']>c['t'] and (i==0 or cues[i-1]['end']<=c['t']) for i,c in enumerate(cues))
    (folder/'preview.srt').write_text('\n'.join(f"{i}\n{srt_time(c['t'])} --> {srt_time(c['end'])}\n{c['text']}\n" for i,c in enumerate(cues,1)),encoding='utf8')
    page=folder/'manifest.json'
    preview=json.loads(page.read_text('utf8'))
    preview['cues']=cues
    page.write_text(json.dumps(preview,ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':
    for lang in sys.argv[1:] or ('zh','en'):
        captions(lang)
