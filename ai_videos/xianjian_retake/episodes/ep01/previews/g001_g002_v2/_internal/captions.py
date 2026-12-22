"""Align captions with the returned remote word times. No local speech model."""
import json,re,difflib,hashlib
from pathlib import Path
import numpy as np
import soundfile as sf
HERE=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
save=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dt=read(HERE/'audio.json')
shots=dt['shots']; final=HERE/'qa/final';qa=HERE/'qa'
for shot,cut in zip(shots,read(HERE/'cut.json'),strict=True):
    assert all(shot.get(k)==cut.get(k) for k in ('scene','id','line','take','lead','tail','split'))
    shot['subs']=cut['subs']
ex=read(final/'excerpts.json')
assert ex['source_sha256']==sha(HERE.parent/'mix.m4a')
groups=[];regions=[(0,8),(8,14),(14,22),(22,33),(33,44)];cues=[];report=[];mismatch=[]
clean=lambda tx:''.join(re.findall(r'[\u3400-\u9fff]',tx))
# Third export returned no remote result. The same performances are already transcribed.
def verify_previous():
    prev=read(qa/'v1-timings.json')['shots']
    x,sr=sf.read(qa/'v1-dialogue-mono.wav',dtype='int16')
    y,rate=sf.read(HERE/'stems/dialogue-mono.wav',dtype='int16')
    assert rate==sr==48000
    delta=prev[14]['sample']-shots[14]['sample']
    l,r=[round(shots[i]['t']*sr) for i in (14,22)]
    assert np.array_equal(y[l:r],x[l+delta:r+delta])
    return dict(shift_samples=delta,dry_sha256=hashlib.sha256(y[l:r]).hexdigest(),basis='第 3 段成混转写连接关闭，结果未知，没有换号重发。该段与上一轮干声音轨的全部样本逐一相等，沿用其已完成的远程转写并重映时间。未核准成混听感。')
check=verify_previous()
for num,(first,last) in enumerate(regions,1):
    rec=ex['groups'][num-1]
    root=final if num!=3 else qa
    target=root/rec['transcript']
    tra=read(target)
    assert tra['source_sha256']==sha(root/rec['source'])
    trans=tra['actual_transcription']
    if num==3:assert read(qa/'excerpts.json')['source_sha256']==sha(qa/'v1-dialogue-mono.wav')
    groups.append({'segment':num,'source':target.relative_to(HERE).as_posix(),'sha256':sha(target),'basis':'mix' if num!=3 else 'identical dialog PCM','actual':trans['text']})
    words=[]
    for w in trans['words']:
        value=clean(w['text'])
        if not value or w['type']!='word':continue
        for j,char in enumerate(value):
            words.append((char,rec['start']+w['start']+(w['end']-w['start'])*j/len(value)))
    for i in range(first,last):
        s=shots[i]
        if not s['take']:continue
        parts=s['subs']; target_text=clean(s['line'])
        w=[(c,t) for c,t in words if s['v0']-.115<=t<s['v1']+.012]
        assert len(w)>0,s['take']
        recognized=''.join(c for c,t in w)
        align=difflib.SequenceMatcher(None,target_text,recognized,autojunk=False)
        matches={a+j:b+j for a,b,n in align.get_matching_blocks() for j in range(n)}
        marks=[max(s['t'],s['v0']-.03)]
        end=min(max(s['end'],shots[i+1]['end'] if s.get('split') else 0),s['v1']+.135)
        if s['take']=='a21':end=s['v0']+.8
        cumulative=0
        for j,part in enumerate(parts[:-1]):
            cumulative+=len(clean(part))
            idx=matches.get(cumulative,round(cumulative*len(w)/len(target_text)))
            edge=w[min(idx,len(w)-1)][1]-.045
            marks.append(max(marks[-1]+.59,min(edge,end-.66*(len(parts)-j-1))))
        marks.append(end)
        assert len(parts)+1==len(marks) and ''.join(parts)==s['line']
        for j,part in enumerate(parts):
            start=round(marks[j],3)
            stop=round(marks[j+1],3)
            assert stop>start and (not cues or start>=cues[-1]['end']-.001),(s['take'],start,stop)
            cues.append(dict(t=start,end=stop,text=part.rstrip('，。'),who=s['speaker'],shot=s['id'],chapter=s['scene']))
        report.append(dict(take=s['take'],expected=target_text,recognized=recognized,ratio=round(align.ratio(),3),marks=[round(a,3) for a in marks],segment=num))
        if recognized!=target_text:mismatch.append(s['take'])
print(len(report),'takes',len(cues),'cues','ASR differences',mismatch)
assert len(report)==32
for c in cues:
    if len(clean(c['text']))/(c['end']-c['t'])>9:print('fast',c['text'],c['t'],c['end'])
def stamp(t):
 msec=round(t*1000)
 return f'{msec//3600000:02}:{msec//60000%60:02}:{msec//1000%60:02}.{msec%1000:03}'
(HERE.parent/'dialogue.vtt').write_text('WEBVTT\n\n'+'\n\n'.join(f"{stamp(c['t'])} --> {stamp(c['end'])}\n{c['text']}" for c in cues)+'\n',encoding='utf8')
save(HERE/'captions.json',cues)
save(qa/'alignment.json',dict(mix_sha256=sha(HERE.parent/'mix.m4a'),identical=check,groups=groups,lines=report,human_approval=False))
