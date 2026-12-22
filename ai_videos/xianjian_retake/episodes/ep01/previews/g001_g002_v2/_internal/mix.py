"""Assemble the two-scene stills review. Only existing recordings, remote voice takes and local editing."""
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
from tools.audio_preview import SR, trimmed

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

voice_dir=EP/'audio/preview/x28_s33_v2'
assets={}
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


def shape(v,keys):
    t=np.arange(len(v),dtype='float32')/SR
    return v*np.interp(t,*zip(*[(sec,db(g)) for sec,g in keys])).astype('float32')[:,None]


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


def voice(shot):
    key=shot['take']
    if not key:return np.zeros(0,dtype='float32')
    source=voice_dir/'lines'/(key+'.wav')
    record=read(voice_dir/'_internal'/(key+'.json'))
    assert record['sha256']==sha(source) and record['text']==shot['line']
    shot['wav']=use(source)
    shot['voice_from']='Seedance 试镜原声' if record.get('direct') else '即梦临时男声' if record['code']=='C03' else '按试镜声样配音'
    if record.get('job_id'): shot['job_id']=record['job_id']
    a=filt(trimmed(source).astype('float32'),72,'highpass')
    if key=='a20':a=filt(a,4400,'lowpass')
    frames=a[:len(a)//960*960].reshape(-1,960)
    rms=np.sqrt(np.mean(frames**2,axis=1))
    active=rms[rms>rms.max()*0.06]
    loud=20*np.log10(np.sqrt(np.mean(active**2)))
    target=-18.8+{'a01':.5,'a02':-.8,'a03':.4,'a12':-.65,'a13':-.5,'a14':-.5,'a19':-2.5,'a20':-1.3,'a21':1,'b04':-.6,'b05':.4,'b08':-.55,'b12':-.4,'b14':-.6,'b17':-1.1}.get(key,0)
    gain=float(np.clip(target-loud,-14,13))
    shot['gain']=round(gain,3)
    return fade(a*db(gain),.005,.009)
def start(n,scene=1):return es[(scene-1)*22+n-1]['t']
def timing():
    total=0
    takes=[]
    for i,s in enumerate(es):
        take=voice(s)
        takes.append(take)
        t=total
        s['t']=timecode(t)
        total+=sample(s['lead'])
        s['v0']=timecode(total)
        s['sample']=total
        total+=len(take)
        s['v1']=timecode(total)
        total+=sample(s['tail'])
        s['end']=timecode(total)
    for i,s in enumerate(es):
        if s.get('split'):
            nxt=es[i+1]
            assert not nxt['take'] and nxt['end']==s['end']
            at=round(s['v1']-s['split'],4)
            assert s['v0']+.66<at<s['v1']-.6
            s['end']=nxt['t']=at
            nxt['voice_over']=s['take']
    assert all(s['end']>s['t']+.5 for s in es)
    return total,takes
total,takes=timing()
duration=timecode(total)
dialogue=np.zeros((total,2),dtype='float32')
dry=np.zeros_like(dialogue)
fx=np.zeros_like(dialogue)
for shot,take in zip(es,takes,strict=True):
    if not len(take): continue
    key=shot['take']
    bal=(.12 if key=='a20' else .035) if shot['speaker']=='李大娘' else -.035
    onset=shot['sample']
    add(dialogue,take,onset,0,bal)
    add(dry,take,onset)
    echo=filt(take,2400,'lowpass')
    for j,(delay,gain) in enumerate([(.023,-23),(.041,-27),(.074,-31),(.113,-34),(.152,-39)]):
        off=key=='a20'
        add(dialogue,echo,onset+sample(delay*(1.65 if off else 1)),gain+(7 if off else 0),.27*(-1)**j)
for i,s in enumerate(es):
    assert (s['t']==0 if i==0 else es[i-1]['end']==s['t'])
    assert s['end']<=duration
    print(s['scene'],s['id'],round(s['t'],2),round(s['end']-s['t'],2),s.get('gain','—'),s.get('take','—'))
save(HERE/'timings.json',{'duration':duration,'shots':es})
# Use an unprocessed delivery of the actual performances, without the score, to align the captions.
sf.write(STEMS/'dialogue-mono.wav',np.clip(dry[:,0],-.999,.999),SR,subtype='PCM_16')
if '--dry' in sys.argv:
    print('length',duration,'seconds. scene 2',start(1,2));sys.exit(0)
# Edit already recorded effects. No local synthesis. The foley timing follows the new performances.
events=[]
def cue(label,x,at,gain,side=0,source='G001/pan98'):
    events.append(dict(label=label,t=round(at,4),gain=round(float(gain),2),source=source))
    add(fx,x,sample(at),gain,side)
def b(n):return start(n,2)
pan=sound(GAME/'pan98.wav')
attack=pan[sample(.337):sample(.47)]
tap=fade(filt(signal.resample_poly(attack,4,1,axis=0),480,'lowpass'),.013,.26)
tap*=.9/max(np.max(abs(tap)),.001)
cue('床边落地',tap,start(4)-.095,-12,-.18)
cue('床脚松了',fade(tap[:sample(.21)],.004,.12),start(6)+2.57,-18,-.11)
cue('锅铲点到额角',fade(pan[sample(.334):],.003,.045),start(16)-.03,-11,.08)
cue('卧房门轻合',tap,start(19)-.53,-18,.3)
cue('放平暗板',tap,start(21)+.63,-13,-.06)
cue('榫口落稳',fade(attack,.004,.064),start(21)+1.88,-19,-.08)
for k,at in enumerate([b(3)+.18,b(3)+.59,b(3)+1.05,b(6)+.19,b(6)+.68,b(19)+.03,b(19)+.35,b(19)+.67,b(19)+1.03,b(19)+1.44]):
    cue('木梯脚步 · 借原击声的低频',fade(tap[:sample(.21)],.006,.14),at,(-24 if k%2==0 else -26)+(-2 if k in (3,4) else 0),-.21+.043*k)
cue('钱袋落手',tap,b(15)+.037,-20)
cue('门扇合拢',tap,b(18)+.69,-15,.2)
cue('门环落下',fade(attack,.002,.075),b(18)+.78,-27,.22)
# Existing non-verbal ambience from the local production library. Verify the original QC ledger before re-use.
amb=ROOT/'ai_videos/shengji_zhilu/episodes/ep01/post/audio/ambience_20261022'
atm={x['id']:x for x in read(amb/'qc_v1.json')['items']}
def room(label,key,at,seconds,level,offset=0,head=.5,tail=.6):
    base=amb/atm[key]['path']
    assert sha(base)==atm[key]['sha256']
    pcm=sound(base)
    count=sample(seconds)
    pcm=np.tile(pcm,(math.ceil((count+sample(offset))/len(pcm)),1))[sample(offset):sample(offset)+count]
    gain=level-20*math.log10(max(np.std(pcm),.0001))
    cue(label,fade(pcm,head,tail),at,gain,0,rel(base))
room('河埠水声','a03_road_river',0,5.45,-30.5,2,.12,1.35)
room('井边早鸟','a02_valley_air',2.21,5.88,-35.6,3,.8,2.15)
room('卧房窗缝','a05_armoury_room',4.8,b(1)-4.6,-47,1,.6,1.2)
room('红门外的巷口','a02_valley_air',b(1)-.6,5.78,-33.8,13,.85,1.38)
room('河边院落','a03_road_river',b(1)+1.04,3.28,-38.5,12,.65,1.02)
room('楼上回廊','a05_armoury_room',b(2)-.32,duration-b(2)+.32,-45,8,.55,.85)
room('门槛之外','a02_valley_air',b(21)-.22,duration-b(21)+.22,-37.5,7,.91,.68)
room('回到水面','a03_road_river',b(22)-.48,duration-b(22)+.48,-38.5,16,.79,.51)
def main_score():
    src=EP/'cue/_internal/wood'
    rec=read(src/'job.json')
    assert rec['state']=='completed'
    original=src/rec['artifacts'][0]
    music=np.zeros_like(dialogue)
    v=sound(original,.46,start(19)+.8)
    add(music,fade(shape(v,[(0,-7),(3.2,-8),(4.45,-16),(6,-17),(8,-19),
        (start(10),-18),(start(11),-17),(start(12)-.4,-21),(start(12)+.8,-26),
        (start(13)+1.9,-24),(start(13)+3.6,-46),(start(14),-46),(start(14)+2.3,-26),
        (start(15),-17),(start(17),-19),(start(18),-20),(start(19)-.3,-31),(start(19)+.46,-80)]),.19,.23),0)
    # Short rest on the hidden floorboard. Re-enter on the wedge, hold the doorway in silence.
    mark=start(21)+.42
    v=sound(original,107.6,b(21)-mark+.6)
    keys=[(mark,-16),(start(22),-12),(b(1)+1.21,-12),(b(2),-15),(b(3),-17),(b(4)-.25,-20),
          (b(6),-20),(b(7)+.34,-16),(b(8)-.05,-25),(b(8)+1.16,-29),(b(9),-20),
          (b(10),-18),(b(11),-19),(b(12)-.12,-23),(b(12)+2.9,-33),(b(13),-38),
          (b(14),-24),(b(15)+.1,-18),(b(16),-19),(b(17),-19),(b(18),-15),
          (b(18)+1.03,-20),(b(19),-14),(b(20)-.2,-18),(b(20)+1.35,-23),(b(21)+.32,-65)]
    add(music,fade(shape(v,[(s-mark,z) for s,z in keys]),1.1,.29),sample(mark))
    return music
def game_score():
    scene=GAME.parent.parent/'G002'
    town=sound(scene/'r03/track49.wav')
    inn=sound(scene/'r01/track31.wav')
    startloop=sound(GAME/'track31.wav')
    music=np.zeros_like(dialogue)
    def loop(data,t0,t1,keys,fade_in,fade_out):
        body=np.tile(data,(math.ceil(sample(t1-t0)/len(data)),1))[:sample(t1-t0)]
        add(music,fade(shape(body,[(s-t0,z) for s,z in keys]),fade_in,fade_out),sample(t0))
    loop(town,0,5.41,[(0,-6),(3.4,-7),(4.36,-11),(5.41,-19)],.2,.9)
    loop(startloop,4.8,b(1)+.42,[(4.8,-10),(start(4),-9),(start(10),-9),(start(12),-18),(start(13),-21),
        (start(14),-32),(start(15),-8),(start(18),-9),(start(19),-52),(start(20)+1.4,-61),(start(21)+.2,-24),(start(22),-5)],.68,.72)
    loop(town[sample(5.4):],b(1)-.22,b(2)+.66,[(b(1),-8),(b(2),-10)],.53,.95)
    loop(inn,b(2)-.19,b(21)+.56,[(b(2),-6),(b(4)-.33,-9),(b(8),-15),(b(9)+.77,-12),(b(10),-9),(b(12),-17),
         (b(14)-.2,-19),(b(15),-9),(b(17),-10),(b(19),-5),(b(20),-10),(b(21)+.27,-28)],.67,.9)
    return music
score=main_score()
rix=game_score()
for name,data in [('dialogue',dialogue),('fx',fx),('score',score),('rix',rix)]:sf.write(STEMS/(name+'.wav'),data,SR,subtype='PCM_24')
tracks=[{'label':label,'path':write_audio(key,data)} for key,label,data in [('mix','器乐版',dialogue+fx+score),('game','实机配乐',dialogue+fx+rix),('dry','纯对白',dry)]]
save(HERE/'audio.json',dict(shots=es,duration=duration,tracks=tracks,sfx=events,hashes=assets))
