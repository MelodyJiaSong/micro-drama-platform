"""Rebuild the G001 stills/voice review. Local editing only. No generation or video export."""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

HERE = Path(__file__).resolve().parent
EP = HERE.parents[2]
ROOT = next(p for p in HERE.parents if (p/'tools/audio_preview.py').is_file())
sys.path.insert(0, str(ROOT))
from tools.audio_preview import SR, line_id, slug, spoken, trimmed

DRAMA = EP.parents[1]
GAME = DRAMA/'0_research/game_capture/_internal/G001/r01'
PUBLISH = HERE.parent
STEMS = HERE/'stems'
STEMS.mkdir(exist_ok=True)
read = lambda path: json.loads(path.read_text(encoding='utf-8'))
rel = lambda p: p.relative_to(ROOT).as_posix()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
db = lambda gain: 10 ** (gain / 20)
sample = lambda seconds: round(float(seconds)*SR)
timecode = lambda samples: round(samples / SR, 4)
es = read(HERE/'cut.json')
spec = read(EP/'audio/_internal/g001_preview.json')
dry_dir = EP/'audio/preview'/spec['audio_version']
dry = read(EP/'audio_preview.json')
probe = read(EP/'_internal/g001_audio_readthrough_asr.json')
assert probe['source_sha256'] == sha(dry_dir/'preview.m4a')
words = probe['actual_transcription']['words']
assert len(dry['items']) == len(es) == 22
assert all(x['title'].startswith(y['id']+' · ') for x,y in zip(dry['items'],es))
story_sources = {s['id']:s for s in read(GAME/'manifest.json')['items']}
assets = {}

def save(path, data):
    content=json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n'
    if path.is_file() and path.read_text(encoding='utf8')==content:
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.writing')
    tmp.write_text(content, encoding='utf-8')
    os.replace(tmp,path)

def use(path):
    key=rel(path)
    if key not in assets:
        assets[key]=sha(path)
    return key

def sound(path, start=0, length=None):
    use(path)
    rate=sf.info(path).samplerate
    value,_ = sf.read(path, start=round(start*rate),frames=-1 if length is None else round(length*rate),always_2d=True,dtype='float32')
    g=math.gcd(rate,SR)
    return signal.resample_poly(value,SR//g,rate//g,axis=0).astype('float32')

def filt(x, freq, kind):
    return signal.sosfilt(signal.butter(2,freq,fs=SR,btype=kind,output='sos'),x,axis=0).astype('float32')

def fade(x,head=.005,tail=.01):
    x=x.copy()
    a,b = min(len(x),sample(head)),min(len(x),sample(tail))
    if a: x[:a]*=np.linspace(0,1,a).reshape((a,)+(1,)*(x.ndim-1))
    if b: x[-b:]*=np.linspace(1,0,b).reshape((b,)+(1,)*(x.ndim-1))
    return x

def add(layer, x, pos, gain=0, balance=0):
    a=max(0,pos)
    b=min(len(layer),pos+len(x))
    if a>=b:return
    block=x[a-pos:b-pos]
    if block.ndim==1:block=block[:,None]
    layer[a:b] += block*db(gain)*np.array([1-balance,1+balance])

def voice(shot):
    if not shot['line']:return np.zeros(0,dtype='float32')
    who=shot['speaker']
    text=shot.get('read',spoken(spec,shot['line']))
    f=dry_dir/'lines'/slug(who)/(line_id(who,text)+'_s1.wav')
    record=read(f.parent/'_internal/records.json')['records'][f.with_suffix('.json').name]
    assert record['text']==text and record['sha256']==sha(f) and record['voice_id']==spec['voices'][who]['voice_id']
    shot['take']=use(f)
    shot['job_id']=record['job_id']
    a=filt(trimmed(f).astype('float32'),78,'highpass')
    n=shot['id']
    if n=='st20':a=filt(a,3850,'lowpass')
    # Match active-speech levels without expanding gaps or removing acting breaths.
    frames=a[:len(a)//960*960].reshape(-1,960)
    rms=np.sqrt(np.mean(frames**2,axis=1))
    active=rms[rms>rms.max()*0.06]
    loud=20*np.log10(np.sqrt(np.mean(active**2)))
    target=-18.6+{'st1':.5,'st2':-.8,'st3':.4,'st12':-1.1,'st13':-.7,'st14':-.6,'st19':-2.6,'st20':-1.2,'st21':1.2}.get(n,0)
    a*=db(np.clip(target-loud,-5,8))
    return fade(a,.004,.009)

def text_cues(i, shot, t0, t1):
    if not shot['line']:return []
    org=dry['cues'][i]
    assert (org['text'],org['who'])==(shot['line'],shot['speaker'])
    assert ''.join(shot['subs'])==shot['line']
    lab=lambda s: re.sub(r'[^\u3400-\u9fff]', '',s)
    chars=[w for w in words if org['t']-.12<=w['start']<=org['end']+.1 and w['type']=='word' and lab(w['text'])]
    edges=[max(shot['t'],t0-.045)]
    count=0
    for part in shot['subs'][:-1]:
        count+=len(lab(part))
        # Boundaries follow the recorded reading rather than equal-duration lines.
        at=t0+chars[count]['start']-org['t']-.065
        edges.append(round(max(edges[-1]+.55,min(t1-.6,at)),3))
    edges.append(min(shot['end'],round(t1+.16,3)))
    return [{'t':round(edges[k],3),'end':round(edges[k+1],3),'who':shot['speaker'],'text':part.rstrip('，。'),'shot':shot['id']} for k,part in enumerate(shot['subs'])]

def proxy(path):
    # A single WebP per still speeds up cold seeks. The PNG remains the board original.
    identity=use(path)
    p=PUBLISH/'frames'/f'{path.stem}_{assets[identity][:10]}.webp'
    if not p.is_file():
        p.parent.mkdir(exist_ok=True)
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(path),'-frames:v','1','-c:v','libwebp','-quality','90',str(p)],check=True)
    return use(p)

def images(shot):
    sid=shot['id']
    p=EP/'scenes/s1/shots'/sid/'planning'
    result=[]
    for offset,key in shot['frames']:
        path=p/f'{sid}_first_frame.png' if key=='main' else p/'inserts'/f'{key}.png'
        at=shot['end']+float(offset) if float(offset)<0 else shot['t']+float(offset)
        assert shot['t']<=at<shot['end'] and (not result or at>result[-1]['t'])
        result.append({'t':round(at,4),'image':proxy(path),'original':rel(path)})
    return result

def shape(v,keys):
    t=np.arange(len(v),dtype='float32')/SR
    return v*np.interp(t,*zip(*[(sec,db(g)) for sec,g in keys])).astype('float32')[:,None]

def film_music():
    src=EP/'cue/_internal/wood'
    job=read(src/'job.json')
    path=src/job['artifacts'][0]
    assert job['state']=='completed' and sf.info(path).duration>299
    # Let the original instrumental land its cadence on the shoulder movement.
    main=sound(path,.46,duration+1)[:total]
    music=np.zeros_like(main)
    add(music,shape(main,[(0,-6),(2.2,-8),(4.4,-9),(6.5,-16),(9,-18),(29,-18),
                          (start(11),-18),(start(12)-.45,-22),(start(12)+.9,-25),(start(13)+2.7,-24),
                          (start(13)+4.45,-43),(start(14),-46),(start(14)+1.8,-24),(start(15),-18),
                          (start(17),-18),(start(18),-21),(start(19)-.3,-31),(start(19)+.33,-80)]),0)
    end=sound(path,297.78-(duration-start(21)+.48),duration-start(21)+.49)
    add(music,fade(end,.56,.66),sample(start(21)-.48),-12)
    return fade(music,.13,.14)

def game_music():
    loop=sound(GAME/'track31.wav')
    # Use the captured loop take, never a game asset extracted outside play.
    body=np.tile(loop,(math.ceil(total/len(loop)),1))[:total]
    return fade(shape(body,[(0,-3),(1,-8),(start(10),-9),(start(12),-20),(start(13),-25),
                            (start(14),-35),(start(15),-8),(start(18),-9),(start(19),-57),
                            (start(20)+1.4,-62),(start(21)+.2,-26),(start(22),-4),(duration-1.1,-3),(duration,-43)]),.2,.58)

def write_audio(name,a):
    # Catch only transient peaks. Leave most samples linear.
    threshold=.72
    ceiling=.849
    out=a.copy()
    mask=np.abs(a)>threshold
    out[mask]=np.sign(a[mask])*(threshold+(ceiling-threshold)*np.tanh((np.abs(a[mask])-threshold)/(ceiling-threshold)))
    path=STEMS/f'{name}.wav'
    sf.write(path,out,SR,subtype='PCM_24')
    target=PUBLISH/f'{name}.m4a'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(path),'-vn','-c:a','aac','-b:a','224k','-movflags','+faststart',str(target)],check=True)
    print(name,round(duration,3),'sec, RMS',round(20*np.log10(np.std(out)),1),'dB, peaks affected',round(100*np.mean(mask),4),'%')
    return use(target)

def start(n):return es[n-1]['t']

def vtime(t):
    msec=round(t*1000)
    return f'{msec//3600000:02}:{msec//60000%60:02}:{msec//1000%60:02}.{msec%1000:03}'

total=0
takes=[]
cues=[]
for i,shot in enumerate(es):
    a=voice(shot)
    takes.append(a)
    shot['t']=timecode(total)
    total+=sample(shot['lead'])
    shot['v0']=timecode(total)
    total+=len(a)
    shot['v1']=timecode(total)
    total+=sample(shot['tail'])
    shot['end']=timecode(total)
    cues.extend(text_cues(i,shot,shot['v0'],shot['v1']))
    shot['views']=images(shot)
    for ref in shot['refs']:
        assert ref in story_sources,ref
duration=timecode(total)
assert all(0<=c['t']<c['end']<=duration and (not i or c['t']>=cues[i-1]['end']) for i,c in enumerate(cues))
dialogue=np.zeros((total,2),dtype='float32')
fx=np.zeros_like(dialogue)
for i, (shot,take) in enumerate(zip(es,takes),1):
    if not len(take):continue
    off=i==20
    bal=(.14 if off else .04) if shot['speaker']=='李大娘' else -.03
    onset=sample(shot['v0'])
    add(dialogue,take,onset,0,bal)
    # Early reflections from the same performance, stronger for the line outside the door.
    echo=filt(take,2400,'lowpass')
    for j,(delay,gain) in enumerate([(.024,-21),(.041,-25),(.074,-30),(.113,-33),(.152,-38)]):
        add(dialogue,echo,onset+sample(delay*(1.7 if off else 1)),gain+(7 if off else 0),.34*(-1)**j)

pan=sound(GAME/'pan98.wav')
attack=pan[sample(.337):sample(.47)]
body=signal.resample_poly(attack,4,1,axis=0)
tap=fade(filt(body,480,'lowpass'),.013,.26)
tap*=.9/max(np.max(abs(tap)),.001)
events=[]
def cue_sound(name,x,at,gain,side):
    events.append(dict(label=name,t=round(at,3),gain=gain,source="pan98"))
    add(fx,x,sample(at),gain,side)
cue_sound('床沿落地，敲击起音降速代用',tap,start(4)-.095,-12,-.18)
cue_sound('按床脚，短击代用',tap[:sample(.21)]*np.linspace(1,0,sample(.21))[:,None],start(6)+1.93,-18,-.11)
cue_sound('锅铲，原声',fade(pan[sample(.334):],.003,.045),start(16)-.012,-10,.08)
cue_sound('门扇合拢，短击代用',tap,start(19)-.53,-17,.3)
cue_sound('放平暗板，短击代用',tap,start(21)+.66,-12,-.06)
cue_sound('榫口落稳，短击代用',fade(attack,.004,.064),start(21)+1.94,-18,-.08)

beds={'mix':film_music(),'game':game_music()}
for name,x in (('dialogue',dialogue),('foley',fx),('score',beds['mix']),('rix',beds['game'])):
    sf.write(STEMS/(name+'.wav'),x,SR,subtype='FLOAT')
tracks=[{'label':'器乐版' if name=='mix' else '游戏配乐版','path':write_audio(name,dialogue+fx+bed)} for name,bed in beds.items()]
(PUBLISH/'dialogue.vtt').write_text('WEBVTT\n\n'+'\n\n'.join(f"{vtime(c['t'])} --> {vtime(c['end'])}\n{c['text']}" for c in cues)+'\n',encoding='utf8')
save(HERE/'timeline.json',dict(shots=es,duration=duration,cues=cues,tracks=tracks,sfx=events,hashes=assets))
