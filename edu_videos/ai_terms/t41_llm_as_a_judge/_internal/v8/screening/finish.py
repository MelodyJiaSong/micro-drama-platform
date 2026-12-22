from build import here,lines,prepare,split
from speak import episode
from difflib import SequenceMatcher
import math, json, hashlib, re, subprocess, sys
from pathlib import Path
import soundfile as sf
import numpy as np

def clean(s):
    return ''.join(c for c in s.lower() if c.isalnum())

def timed(text,words,start,end):
    chars=[]
    moments=[]
    for w in words:
        if not start-.08<=(w['start']+w['end'])/2<end+.12:continue
        v=clean(w['text'])
        chars.extend(v)
        moments.extend(w['start']+(w['end']-w['start'])*i/len(v) for i in range(len(v)))
    a=clean(text)
    matcher=SequenceMatcher(None,a,''.join(chars),autojunk=False)
    mapped={0:start,len(a):end}
    for i,j,size in matcher.get_matching_blocks():
        for h in range(size):
            if i+h>0:mapped[i+h]=moments[j+h]
    x=sorted(mapped)
    y=[mapped[h] for h in x]
    parts=split(text)
    result=[]
    n=0
    for part in parts:
        moment=max(start,float(np.interp(n,x,y))-.07)
        if result and moment-result[-1][0]<.9 and len(result[-1][1])+len(part)<=25:
            result[-1][1]+=part
        else:
            result.append([moment,part])
        n+=len(clean(part))
    return result,round(matcher.ratio(),3),''.join(chars)

def assemble():
    prepare()
    all_lines=list(lines())
    offset=0
    data=[]
    reports=[]
    chapters=[]
    for i in range(1,6):
        folder=here/'mix'/('5b' if i==5 else str(i))
        if not (folder/'timeline.json').exists():break
        wav=folder/'preview.wav'
        shots=json.loads((folder/'timeline.json').read_text('utf8'))
        transcript=folder/'transcript.json'
        words=[]
        if transcript.exists():
            doc=json.loads(transcript.read_text('utf8'))
            assert doc['source_sha256']==hashlib.sha256((folder/'preview.m4a').read_bytes()).hexdigest()
            words=doc['actual_transcription']['words']
        chapters.append(wav)
        for j,s in enumerate(shots,1):
            k=len(data)+1
            c,idx,title,body=all_lines[k-1]
            assert (i,j,body)==(c,idx,s['lines'][0]['text'])
            start=s['start']
            end=start+s['duration']
            cues,ratio,heard=timed(body,words,start,end)
            if not words:
                assert i==5
                sr=sf.info(str(wav)).samplerate
                pcm,_=sf.read(str(wav),start=round(start*sr),frames=round(s['duration']*sr))
                w=sr//50
                amp=np.sqrt(np.mean(pcm[:len(pcm)//w*w].reshape(-1,w)**2,axis=1))
                quiet=amp < max(.001,np.percentile(amp,80)*.08)
                spans=np.flatnonzero(np.diff(np.r_[False,quiet,False])).reshape(-1,2)
                pauses=[start+(b-1)*w/sr for a,b in spans if b-a>=5]
                for n,cue in enumerate(cues[1:],1):
                    possible=[q for q in pauses if abs(q-cue[0])<.68 and q>cues[n-1][0]+.9 and q<(cues[n+1][0] if n+1<len(cues) else end)-.9]
                    if possible:cue[0]=min(possible,key=lambda q:abs(q-cue[0]))
            reports.append(dict(k=k,alignment='remote' if words else 'estimated_pause',ratio=ratio,rate=round(len(body)/s['duration'],2),heard=heard,text=body))
            data.append(dict(k=k,i=i,j=j,title=title,start=round(offset+(0 if j==1 else start-.32),3),speech_end=round(offset+end,3),cues=[[round(t+offset,3),v] for t,v in cues]))
        offset+=sf.info(str(wav)).duration
    print(len(data),'shots',round(offset,3),'seconds',flush=True)
    (here/'check_audio.json').write_text(json.dumps(reports,ensure_ascii=False,indent=1),encoding='utf8')
    print([(r['k'],r['ratio'],r['rate']) for r in reports if r['ratio']<.87 or r['rate']>6.6 or r['rate']<3.6])
    if len(data)!=40:return
    adjusted=here/'mix'/'screening.wav'
    sr=sf.info(str(chapters[0])).samplerate
    pos=0
    with sf.SoundFile(str(adjusted),'w',samplerate=sr,channels=1,subtype='PCM_16') as output:
        for i,s in enumerate(data):
            src=here/'mix'/('5b' if s['i']==5 else str(s['i']))
            shot=json.loads((src/'timeline.json').read_text('utf8'))[s['j']-1]
            sound,_=sf.read(str(src/'preview.wav'),start=round(shot['start']*sr),frames=round(shot['duration']*sr),dtype='float32')
            speed=max(.78,min(1,4.85/reports[i]['rate']))
            if speed<.99:
                buf=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','pipe:0','-af',f'atempo={speed:.6f}','-f','f32le','pipe:1'],input=sound.tobytes(),capture_output=True,check=True)
                sound=np.frombuffer(buf.stdout,dtype='float32')
            s['start']=round(pos/sr,3)
            lead=1.15 if s['j']==1 else .32
            output.write(np.zeros(round(lead*sr)))
            pos+=round(lead*sr)
            base=s['speech_end']-shot['duration']
            for cue in s['cues']:
                cue[0]=round(pos/sr+max(0,cue[0]-base)*len(sound)/sr/shot['duration'],3)
            output.write(sound)
            pos+=len(sound)
            s['speech_end']=round(pos/sr,3)
            gap=1.9 if s['j']==8 else 1.4 if s['k'] in [1,4,6,21,33,41,43,49,55,65,71] else .69
            output.write(np.zeros(round(sr*gap)))
            pos+=round(sr*gap)
            s['end']=round(pos/sr,3)
            assert s['start']<=s['cues'][0][0]<s['cues'][-1][0]<s['end']
    (here/'timing.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    print('mixed length',data[-1]['end'],flush=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(adjusted),'-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart',str(here/'lecture.m4a')],check=True)
    html=(here/'player.html').read_text('utf8').replace('/*LESSON*/',json.dumps(data,ensure_ascii=False)).replace('/*ART*/',(here/'art.js').read_text('utf8'))
    (here/'atlas.html').write_text(html,encoding='utf8')
    print('captions',sum(len(s['cues']) for s in data))
if __name__=='__main__':assemble()
