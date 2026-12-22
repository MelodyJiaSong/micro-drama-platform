from speak import here,lines,prepare
import json,re,math,base64,wave
from pathlib import Path
from html import escape

def split(text):
    raw=re.split(r'(?<=[。！？；])(?=[^”’」])',text)
    spans=[]
    for phrase in raw:
        if not phrase:continue
        while len(phrase)>25:
            cuts=[i for i in range(7,min(len(phrase)-5,25)) if phrase[i-1] in '，、：；。？ ”' and phrase[i] not in '”’」']
            if cuts:k=min(cuts,key=lambda x:abs(x-min(20,len(phrase)/2)))
            else:
                k=20
                while k>13 and (phrase[k].isascii() and phrase[k-1].isascii()):k-=1
            spans.append(phrase[:k]);phrase=phrase[k:]
        if spans and len(phrase)<6 and len(spans[-1]+phrase)<=25:spans[-1]+=phrase
        elif phrase:spans.append(phrase)
    assert ''.join(spans)==text
    return spans

def script():
    out=[];t=0
    for i,j,title,body in lines():
        k=(i-1)*8+j
        wav=here/'audio'/f'l{k:02}'/f'l{k:02}_s1.wav'
        start=t
        length=None
        if wav.exists():
            import soundfile
            length=soundfile.info(str(wav)).duration
        parts=split(body)
        times=[max(2.0,sum(1 if not c.isascii() else .62 for c in p)/4.65+(.7 if '？' in p else .25)) for p in parts]
        scale=length/sum(times) if length else 1
        cue=[]
        for phrase,d in zip(parts,times):
            cue.append([round(t,3),phrase])
            t+=d*scale
        t+=1.45 if j==8 else .65
        out.append(dict(i=i,j=j,k=k,start=round(start,3),end=round(t,3),title=title,cues=cue))
    return out

if __name__=='__main__':
    prepare()
    data=script()
    assert len(data)==40
    print('shots',len(data),'duration',data[-1]['end'],'cues',sum(len(s['cues']) for s in data))
    html=(here/'player.html').read_text('utf8').replace('/*LESSON*/',json.dumps(data,ensure_ascii=False)).replace('/*ART*/',(here/'art.js').read_text('utf8'))
    (here/'atlas.html').write_text(html,encoding='utf8')
