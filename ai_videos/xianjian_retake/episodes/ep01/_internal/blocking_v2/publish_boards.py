from common import *
from copy import deepcopy
from layout import windows
from compile_blocks import p27
from contract import frame_key
import subprocess
# Chapter versions and the full series use their own local clocks.
v=read(NEXT/'audio_preview.json')
v['navigation']=[dict(href='/drama?drama=ai_videos/xianjian_retake&deck=board',label='逐镜故事板'),dict(href='/drama?drama=ai_videos/xianjian_retake&deck=frames&part=ep01',label='导演提示词')]
save(NEXT/'audio_preview.json',v)
dirs={'s1-s6':NEXT}
def retime(item,offset):
    x=deepcopy(item)
    for e in [x]+x.get('frames',[]):
        for a in ['t','end']:
            if a in e:e[a]=round(e[a]+offset,7)
    return x
for i,ch in enumerate(v['chapters']):
    sid=ch['id'];folder=ep/'previews'/('ep01_blocking_v2_'+sid)
    folder.mkdir(parents=True,exist_ok=True)
    dirs[sid]=folder
    rows=[u for u in v['items'] if u['chapter']==sid]
    start=rows[0]['t'];end=rows[-1]['end']
    part=folder/'_internal/mix.wav'
    part.parent.mkdir(parents=True,exist_ok=True)
    if not part.exists():
        subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i',root/v['audio'],'-ss',str(start),'-t',str(end-start),'-c:a','pcm_s24le',part],check=True)
    cues0=[dict(c,t=round(max(c['t']-start,0),6),end=round(min(c['end'],end)-start,6)) for c in v['cues'] if c['t']<end and c['end']>start]
    doc=dict(v,items=[retime(u,-start) for u in rows],audio=rel(part),cues=cues0,chapters=[dict(ch,t=0)],duration=end-start,title=ch['title']+' · 调度版')
    save(folder/'audio_preview.json',doc)
full=ep/'previews/arc_s1_s47_blocking_v2'
arc=read(ep/'previews/arc_s1_s47/audio_preview.json')
origin=arc['chapters'][6]['t']
delta=v['duration']-origin
arc['items']=v['items']+[retime(u,delta) for u in arc['items'] if u['t']>=origin-.001]
assert len(arc['items'])==399
arc['cues']=v['cues']+[retime(u,delta) for u in arc['cues'] if u['t']>=origin-.001]
arc['chapters']=v['chapters']+[retime(u,delta) for u in arc['chapters'][6:]]
arc['duration']+=delta
audio=full/'_internal/arc.m4a'
audio.parent.mkdir(exist_ok=True,parents=True)
if not audio.exists():
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i',root/v['audio'],'-i',root/arc['audio'],'-filter_complex',f'[0:a]aresample=48000,asetpts=PTS-STARTPTS[a];[1:a]atrim=start={origin},aresample=48000,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[out]','-map','[out]','-c:a','aac','-b:a','224k',audio],check=True)
arc['audio']=rel(audio)
arc['tagline']='EP01 彩色调度版 · 后续场次保留现有分镜'
save(full/'audio_preview.json',arc)
book=ASSETS/'_internal/continuity.json'
nav=ASSETS/'_internal/review_navigation.json'
paths={i['chapter']+'/'+i['shot']:i['image'] for i in v['items']}
for f in (book,nav):
    obj=read(f)
    for entry in obj['scenePreviews']:
        if entry['id'] in dirs:entry.update(path=rel(dirs[entry['id']]),audio=True)
    if f==book:
        obj['preview']=rel(full)
        for group in obj['groups']:
            for card in group['cards']:
                for sh in card['shots']:
                    k=sh['scene']+'/'+sh['shot']
                    if k in paths:sh['image']=paths[k]
        props=next(g for g in obj['groups'] if g['id']=='props')
        props['cards']=[c for c in props['cards'] if c['id']!='white-wine-pot']
        props['cards'].append(dict(id='white-wine-pot',name='白瓷桂花壶',role='后厨 · 退酒 · 门槛交接',summary='单耳、细颈、梨形腹，壶口没有另接的侧嘴。空壶与满壶共用同一件。',evidence='S4 桌上酒壶为造型来源，四个角度来自同一 Blender 模型。',images=[dict(label=l,path=rel(t)) for t,l in zip([p27]+sorted((p27.parent/'views').glob('*.png')),['正面','斜侧','背面','单耳侧'])],origins=[rel(p27.parent)],sources=[],related=[],shots=[dict(scene=i['chapter'],shot=i['shot'],image=i['image'],text=i['note']) for i in v['items'] if frame_key(i) in ['4.8','4.12','5.6','5.7','5.8','5.9','6.2']]))
    else:
        for k in paths:obj.get('frameThumbs',{}).pop(k,None)
    save(f,obj)
print(len(v['items']),len(arc['items']),rel(NEXT))

