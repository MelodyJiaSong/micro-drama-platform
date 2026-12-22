from pathlib import Path
import json,re,subprocess,sys
import numpy as np
from PIL import ImageFont

P=Path(__file__).resolve().parents[1];REPO=P.parents[4];V=P/'_internal/subtitle_280';FONT=REPO/'.cache/fonts/misans/MiSans-Regular.ttf'
sys.path.insert(0,str(REPO))
from tools.subtitle_style import SubtitleStyle
STYLE=SubtitleStyle();MAX_WIDTH=STYLE.settings['max_width_px'];CENTER_X=518;BOTTOM_Y=1920-STYLE.settings['safe_bottom_px']

def tokens(text,lang):
    if lang=='en':return re.findall(r'(?:three hundred and fifty|three hundred and twenty|six and a half|thirteen hundred|three fifty|four hundred)[,.;:?!]?|\S+',text,flags=re.I)
    return re.findall(r'CR\d+|[A-Za-z]+|\d+(?:\.\d+)?|设计定型|更快的高铁|紧急制动|制动距离|运营目标|停站|线路|公里|千米|分钟|小时|北京|上海|停车|制动|[零〇一二三四五六七八九十百千万亿两]+|[^\s]',text)

def join(ts,lang):return re.sub(r'- +','-',' '.join(ts)) if lang=='en' else ''.join(ts)

def wrap(ts,lang,font):
    lines=[];line=[]
    for token in ts:
        if font.getlength(join(line+[token],lang))<=MAX_WIDTH:line.append(token);continue
        if not line:raise ValueError('single subtitle token exceeds safe width')
        if lang=='zh' and re.fullmatch(r'[，。！？；：、,.!?;:]',token) and len(line)>1:
            tail=line.pop();lines.append(join(line,lang));line=[tail,token]
        else:lines.append(join(line,lang));line=[token]
    if line:lines.append(join(line,lang))
    if len(lines)==2:
        choices=[]
        for k in range(1,len(ts)):
            a=join(ts[:k],lang);b=join(ts[k:],lang)
            if re.match(r'^[，。！？；：、,.!?;:]',b):continue
            wa,wb=font.getlength(a),font.getlength(b)
            if max(wa,wb)<=MAX_WIDTH:choices.append((abs(wa-wb),a,b))
        if choices:
            _,a,b=min(choices);lines=[a,b]
    return lines

def parts(text,lang,font):
    todo=[]
    for token in tokens(text,lang):
        if lang=='en' and font.getlength(token)>MAX_WIDTH:
            for word in token.split():
                todo.extend(re.findall(r'[^-]+-?',word) if font.getlength(word)>MAX_WIDTH and '-' in word else [word])
        else:todo.append(token)
    result=[]
    while todo:
        good=0
        for n in range(1,len(todo)+1):
            if len(wrap(todo[:n],lang,font))>2:break
            good=n
        if not good:raise ValueError('subtitle cannot be wrapped')
        if good<len(todo):
            preferred=[n for n in range(max(1,int(good*.55)),good+1) if re.search(r'[，。！？；,.!?;:]$',todo[n-1])]
            if preferred:good=preferred[-1]
            # Keep a meaningful final phrase rather than an isolated word or punctuation.
            while good>1:
                tail=join(todo[good:],lang)
                meaningful=len(re.sub(r'\W','',tail))>=6 if lang=='zh' else len(tail.split())>=3
                if meaningful:break
                if len(wrap(todo[good-1:],lang,font))>2:break
                good-=1
            while good>1 and re.match(r'^[，。！？；：、,.!?;:]',todo[good]):good-=1
        current=todo[:good];todo=todo[good:];lines=wrap(current,lang,font);assert len(lines)<=2
        weight=sum(len(x.split()) for x in current) if lang=='en' else sum(len(x) for x in current)
        result.append({'text':join(current,lang),'lines':lines,'weight':max(1,weight)})
    return result

def quiet_energy(audio):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(audio),'-f','f32le','-ar','16000','-ac','1','-'])
    a=np.frombuffer(raw,dtype='<f4');a=a[:len(a)//160*160].reshape(-1,160)
    return np.sqrt(np.mean(a*a,axis=1))

def snap(t,energy,lo,hi):
    a=max(int(lo*100),int((t-.35)*100));b=min(int(hi*100),int((t+.35)*100),len(energy)-1)
    if b<=a:return t
    ix=np.arange(a,b+1);rms=energy[ix];scale=max(float(np.quantile(rms,.8)),.002)
    score=rms/scale+.5*np.abs(ix/100-t)
    return round(float(ix[np.argmin(score)])/100,2)

def stamp(t,ass=False):
    unit=100 if ass else 1000;n=round(t*unit);h=n//(3600*unit);m=n//(60*unit)%60;s=n//unit%60;fraction=n%unit
    return f'{h}:{m:02}:{s:02}.{fraction:02}' if ass else f'{h:02}:{m:02}:{s:02},{fraction:03}'

def build(lang):
    d=json.loads((P/('audio_preview.json' if lang=='zh' else 'audio_preview.en.json')).read_text(encoding='utf-8'));size=round(STYLE.font_px(lang,1080,1920));font=ImageFont.truetype(str(FONT),size);energy=quiet_energy(REPO/d['audio']);events=[]
    for i,cue in enumerate(d['cues']):
        chunks=parts(cue['text'],lang,font);total=sum(c['weight'] for c in chunks);bounds=[cue['t']];weight=0
        for c in chunks[:-1]:
            weight+=c['weight'];ideal=cue['t']+(cue['end']-cue['t'])*weight/total
            remaining=len(chunks)-len(bounds);lo=bounds[-1]+.65;hi=cue['end']-.65*remaining
            bounds.append(snap(ideal,energy,lo,hi) if hi>lo else ideal)
        bounds.append(cue['end'])
        for c,start,end in zip(chunks,bounds,bounds[1:]):
            widths=[float(font.getlength(x)) for x in c['lines']];assert max(widths)<=MAX_WIDTH,(lang,c,widths)
            box=[CENTER_X-max(widths)/2-6,BOTTOM_Y-len(c['lines'])*size*1.35-6,CENTER_X+max(widths)/2+6,BOTTOM_Y+6]
            assert box[0]>=84 and box[2]<=952 and box[1]>=1360 and box[3]<=1690,(lang,c['text'],box)
            events.append({'line':f'l{i+1:02}','start':round(start,3),'end':round(end,3),'text':c['text'],'lines':c['lines'],'font_px':size,'widths':widths,'planned_bbox':box})
    out=V/'subtitles';out.mkdir(exist_ok=True)
    srt='\n\n'.join(f"{i+1}\n{stamp(e['start'])} --> {stamp(e['end'])}\n"+'\n'.join(e['lines']) for i,e in enumerate(events))+'\n';(out/f'{lang}.srt').write_text(srt,encoding='utf-8')
    header=f'''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Default,MiSans,{size},&H00FFFFFF,&H00FFFFFF,&H60000000,&H80000000,0,0,0,0,100,100,0,0,3,3,0,2,84,128,{STYLE.settings['safe_bottom_px']},1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
    body=[]
    for e in events:
        text=r'\N'.join(x.replace('{',r'\{').replace('}',r'\}') for x in e['lines'])
        body.append(f"Dialogue: 0,{stamp(e['start'],True)},{stamp(e['end'],True)},Default,,0,0,0,,{{\\an2\\pos({CENTER_X},{BOTTOM_Y})}}{text}")
    (out/f'{lang}.ass').write_text(header+'\n'.join(body)+'\n',encoding='utf-8')
    (out/f'{lang}.json').write_text(json.dumps({'language':lang,'events':events,'style_source':'.agents/references/project/subtitle_style.json','font_px':size,'bottom_anchor_margin_px':STYLE.settings['safe_bottom_px'],'safety':{'frame':[1080,1920],'safe_x':[84,952],'safe_y':[1360,1690],'max_lines':2,'max_width':MAX_WIDTH},'alignment':'approved utterance endpoints; word/character weighting snapped to audio-energy minima, not ASR or word alignment','source_audio':d['audio'],'duration':d['duration']},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(lang,len(events),'subtitle events; all planned bounds inside safe area')

if __name__=='__main__':
    for lang in ['zh','en']:build(lang)
