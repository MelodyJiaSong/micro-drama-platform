import json,hashlib,subprocess as sp
from pathlib import Path
import numpy as np
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];p=d/'previews';g=d.parents[1]/'0_research/game_capture/_internal';q=p/'ep03_peach141';q.mkdir(exist_ok=True)
def read(f):return json.loads(f.read_text('utf8'))
def dump(f,x):f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
def run(*args):return sp.check_output(['ffmpeg','-v','error','-nostdin','-y',*args])
def pcm(f):return np.frombuffer(run('-i',f,'-vn','-ar','48000','-ac','2','-f','f32le','-'),np.float32).reshape(-1,2)
def ts(v):
 n=round(v*100);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
items=[];dur=1571/24
beats=read(w/'beats.json')
def shot(j,t,name,detail,sub='',photo=0):
 f=1+round(24*(photo or t+.22));im=w/f'frames/f{f:04}.jpg';assert im.exists()
 items.append(dict(t=t,title='S38 · '+name,shot='st'+str(j),key='s38_st'+str(j),chapter='s38',note=detail,detail=detail,subtitle=sub,image=im.as_posix(),badge='Blender · 桃林走位',referenceUse='preview-only'))
shot(2,0,'桥头收步','逍遥在桥边俯身，正对刻字。',photo=.7)
shot(4,61/24,'仙灵洞天','从肩后看清迎着来人的竖排朱字。','仙灵洞天？',3.57)
shot(5,109/24,'转向花径','逍遥抬眼，沿着桃林石径去找药。',photo=5.48)
ass=['''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cue,Microsoft YaHei,34,&H00E8F5FF,&H00FFFFFF,&H73161916,&H90161916,0,0,0,0,100,100,2,0,3,8,0,7,50,50,44,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text''']
def caption(t,end,text):
 ass.append(f'Dialogue: 0,{ts(t)},{ts(end)},Cue,,0,0,0,,'+r'{\fad(90,130)}'+text)
base=g/'G038/r01';music=pcm(base/'bgm.mp3');record=pcm(base/'route.mp4')
first=pcm(p/'ep03_lotus_take140/water.mp4')[:2407*2000][-7*48000:].copy()
mix=np.zeros((1571*2000,2),'f');mix[:len(first)]=first
start=round(6.64*48000);a=round(9.77*48000)
track=music[a:a+len(mix)-start].copy()
track[:24000]*=np.linspace(0,1,24000)[:,None];track[-50400:]*=np.linspace(1,0,50400)[:,None]
mix[start:]+=track*.84
t0=round(14.2*48000);t1=t0+39000
m=music[t0:t1,0];r=record[t0:t1,0]
corr=np.corrcoef(m,r)[0,1];print('original mix correlation',corr)
effects=[e['ms'] for e in read(base/'evidence.json')['events']if e['op']=='sfx']
count=0
for j,h in enumerate(beats):
 begin=round(h['start']*24)/24;hit=h['arrive'];end=h['end']
 if j==8:
  shot(14,begin,'绕向石桥','穿过桃林，靠近两尊石像之间的桥口。',photo=begin+2)
  shot(15,round((hit-.91)*24)/24,'桥口遇阻','一股力量将李逍遥挡了回来。他踉跄后退，重新站稳。',photo=hit+.32)
  shot(16,hit+1.55,'再望桥头','逍遥没看见挡住自己的东西，转身另找出路。',photo=hit+2.0)
 elif j==13:
  shot(21,begin,'树桩旁','池边剩下一件蓝衫，逍遥停住。',photo=hit+.46)
  shot(22,round((hit+1.15)*24)/24,'谁的衣裳','蓝衫旁有一支白花簪。接下一场隔树问话。',photo=hit+2.25)
 else:
  kind=h['kind'];count+=1
  text=('获得'if kind=='水果'else'摘得')+kind
  shot(j+6 if j<8 else j+8,begin,f'{count:02} · '+text,['沿石岸上行','折至水边','绕过池角','蹲下辨草','走到北边','转到东侧','沿池边南行','去桥头前再摘一颗','绕回池畔','沿小池南侧走','在邻树再找一次','折向南端'][count-1],photo=hit+.18)
  caption(hit+.17,min(end+.12,hit+1.33),text)
  if corr>.94:
   t=round((effects[count-1]/1000-.032)*48000);k=round((hit+.16)*48000);n=28800
   cue=(record[t:t+n]-music[t:t+n]*(np.dot(m,r)/np.dot(m,m)))
   cue[:800]*=np.linspace(0,1,800)[:,None];cue[-3600:]*=np.linspace(1,0,3600)[:,None]
   mix[k:k+n]+=cue*.80
assert count==len(effects)==12
for j,x in enumerate(items):
 x['end']=items[j+1]['t'] if j+1<len(items) else dur
 assert x['end']>x['t']
(w/'event.ass').write_text('\n'.join(ass),'utf8')
mix*=min(1,.86/np.max(np.abs(mix)))
mix.astype('<f4').tofile(w/'mix.f32')
assert len(list((w/'frames').glob('f*.jpg')))==1571
vid=q/'peach141.mp4'
run('-framerate','24','-start_number','1','-i',w/'frames/f%04d.jpg','-f','f32le','-ar','48000','-ac','2','-i',w/'mix.f32','-vf','ass='+w.as_posix()+'/event.ass,format=yuv420p','-c:v','libx264','-crf','16','-preset','veryfast','-threads','8','-c:a','aac','-b:a','224k','-movflags','+faststart',vid)
digest=sha(vid);z=dict(version=3,part='ep03',title='桃林遇阻 · 仙灵洞天',lang='zh',items=items,tagline='Blender 动画初稿 141 · 读碑、探路、折返、发现蓝衫',duration=dur,chapters=[dict(id='s38',title='桃林遇阻',t=0)],video=vid.as_posix(),sha256=digest,editVersion=digest[:12],referenceUse='preview-only',navigation=[dict(label='实机对照',href='/episode-preview?path='+p.as_posix()+'/ep03_cave140&v=3fd96db1dc84')])
dump(q/'preview.json',z);dump(w/'delivery.json',dict(preview=z,blend=sha(w/'Peach141.blend'),cueSource=sha(base/'route.mp4'),audioMatch=corr))
print(digest,len(items),flush=True)

