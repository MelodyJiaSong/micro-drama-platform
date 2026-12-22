from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,zipfile
here=Path(__file__).resolve().parent
episode=here.parents[2]
root=episode.parents[2]
dest=episode/'previews'/'judge-en-v10'
dest.mkdir(exist_ok=True,parents=True)
assets=here/'boards'
assets.mkdir(exist_ok=True)
def rel(path):return path.relative_to(root).as_posix()
if 'capture' in sys.argv:
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge')
        t=b.new_page(viewport={'width':1440,'height':900})
        t.goto((here/'atlas.html').as_uri())
        t.add_style_tag(content='*{transition:none!important}#cover,#sub,header,#controls,footer,nav,#seek,#dashes{display:none!important}main{width:1440px}#film{width:1440px}')
        for i in range(35):
            t.evaluate("i=>{const s=S[i];draw(s.start+(s.end-s.start)*.83)}",i)
            t.screenshot(path=str(assets/f"s{i+1:02}.png"),clip=dict(x=0,y=0,width=1440,height=810))
        b.close()
if 'publish' in sys.argv:
    data=json.loads((here/'timing.json').read_text('utf8'))
    chapters=[]
    labels=['Definition and scale','Workflow','Failure modes','Better methods','Incident lab']
    items=[]
    cues=[]
    for s in data:
        i,j=s['i'],s['j']
        if j==1:chapters.append(dict(id=f's{i}',t=s['start'],title=labels[i-1]))
        img=assets/f"s{s['k']:02}.png"
        assert img.exists() and img.stat().st_size>10000
        items.append(dict(t=s['start'],end=s['end'],chapter=f's{i}',image=rel(img),title=f"S{i} · {j:02} {s['title']}"))
        for n,(start,text) in enumerate(s['cues']):
            end=s['cues'][n+1][0] if n<len(s['cues'])-1 else s['speech_end']
            assert end>start
            cues.append(dict(t=start,end=end,text=text,who='Lecturer'))
    meta=dict(version='judge-en-v10',title='LLM as a Judge',tagline='Engineering lecture · English AI narration',audio=rel(here/'lecture.m4a'),duration=data[-1]['end'],chapters=chapters,items=items,cues=cues,lang='en',languages=[dict(lang='en',label='English')])
    (dest/'audio_preview.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),encoding='utf8')
    print(len(cues),'cues,',len(items),'boards',rel(dest))
    with zipfile.ZipFile(here/'Judge.zip','w',zipfile.ZIP_STORED) as z:
        for f in ('atlas.html','lecture.m4a','map.html'):z.write(here/f,f)
    with zipfile.ZipFile(here/'Judge.zip') as z:assert z.testzip() is None
