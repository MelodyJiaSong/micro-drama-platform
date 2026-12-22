"""One non-destructive changeover from rehearsal v1 to the two-chapter stills and audio cut."""
from __future__ import annotations
from preserve import *
import math, sys, re, subprocess, os
from urllib.parse import quote
from decimal import Decimal, ROUND_HALF_UP
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0,str(REPO))
from tools.audio_preview import layout,mix,spoken,line_id,trimmed,SR,output_directory
import numpy as np
import soundfile as sf
P=HERE.parent
A=REPO/'.audit/adhoc_agents/2026-12-19/ai_video_management-20261219-100345'
CAP=D/'0_research/game_capture/_internal'
CHAR=D/'2_世界观人设/characters'
V=EP/'audio/preview/x28_s33_v2'
TITLE='木头剑与五百文'
ACT={'c1_李逍遥':'c1-1_X28','c2_李大娘':'c2-1_S33'}
NAMES={'c1':'李逍遥','c2':'李大娘','c3':'苗人头领','c4':'两名随从','c5':'门边醉汉'}
WORLD={k:REPO/v for k,v in {"gallery":"ai_videos/xianjian_retake/2_世界观人设/background/yuhang/bg5_客栈回廊/bg5_客栈回廊.png","hall":"ai_videos/xianjian_retake/2_世界观人设/background/yuhang/bg6_客栈大堂/bg6_客栈大堂.png","kitchen":"ai_videos/xianjian_retake/2_世界观人设/background/yuhang/bg7_客栈后厨/bg7_客栈后厨.png","front":"ai_videos/xianjian_retake/2_世界观人设/background/yuhang/bg8_客栈门面/bg8_客栈门面.png","port":"ai_videos/xianjian_retake/2_世界观人设/background/yuhang/bg9_余杭水岸/bg9_余杭水岸.png","guests":"ai_videos/xianjian_retake/2_世界观人设/characters/_internal/casting/G002/ensemble/three_guests.png","leader":"ai_videos/xianjian_retake/2_世界观人设/characters/_internal/casting/G002/ensemble/lead_guest.png","drunk":"ai_videos/xianjian_retake/2_世界观人设/characters/_internal/casting/G002/ensemble/man_at_door.png","market":"ai_videos/xianjian_retake/2_世界观人设/background/yuhang/bg10_临河早市/bg10_临河早市.png","well":"ai_videos/xianjian_retake/2_世界观人设/background/yuhang/bg11_井边人家/bg11_井边人家.png","lane":"ai_videos/xianjian_retake/2_世界观人设/background/yuhang/bg12_竹篱小巷/bg12_竹篱小巷.png"}.items()}
GAME='/game-capture?drama='+rel(D)+'&scene='
BOARD='/storyboard-preview?path='+rel(EP)
HREF='/episode-preview?path='+rel(P)+'&audio=1&screen=1'
DRY='/episode-preview?path='+rel(EP)+'&audio=1'
META={'s1':dict(id='s1',location='余杭客栈 · 楼上卧房',time='清晨',purpose='他嘴上要做大侠，出门前却把床脚修好了。'),
      's2':dict(id='s2',location='余杭客栈 · 楼上回廊和大堂',time='同一清晨',purpose='逍遥收了五百文，答应替人把守楼梯。第一件差事就让他笑不出来了。')}
QUEST={'s1':'婶婶问他会不会走，他为什么只提一顿饭？','s2':'收了五百文的李逍遥，会把门口这个人赶走吗？'}
CHAPTERS=[dict(id='s1',title='一 · 木头剑',t=0),dict(id='s2',title='二 · 五百文',t=85)]
digest=lambda x:hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
display=lambda t:float(Decimal(str(t)).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))
at=lambda t:('%0.2f'%t).rstrip('0').rstrip('.')
when=lambda t:f'{int(t)//60:02}:{int(t)%60:02}'
def folder(s):return EP/'scenes'/s['scene']/'shots'/s['id']
def primary(s):return folder(s)/'planning'/(s['id']+'_first_frame.png')
def pmp(p):return p.with_name(p.stem+'_prompt.txt')

def merged():
    audio=read(HERE/'audio.json')
    cut=read(HERE/'cut.json')
    for src,fp in audio['hashes'].items():assert sha(REPO/src)==fp,src
    assert len(cut)==len(audio['shots'])==44
    for a,b in zip(audio['shots'],cut):
        for k in ('scene','id','line','speaker','take','split','lead','tail'):assert a.get(k)==b.get(k),(k,a['id'])
        a.update(b)
        for _,im in a['art']:assert (REPO/im).is_file(),im
    assert audio['shots'][22]['t']==85 and audio['shots'][-1]['end']==audio['duration']
    assert all(a['end']==b['t'] for a,b in zip(audio['shots'],audio['shots'][1:]))
    assert all((REPO/t['path']).is_file() for t in audio['tracks'])
    return audio
doc=merged()
S=doc['shots']
story=read(HERE/'story-candidate.json')
assert all(s['line'] in story['content']['text'] for s in S)
assert not story.get('approved_revision')
def sound_review():
    """Use existing timed performances exactly once, without invoking speech generation."""
    spec={'title':TITLE,'path':rel(EP),'lang':'zh','audio_version':'x28_s33_v2',
          'defaults':{'min':4,'lead':1,'tail':1,'gap':.25},'scenes':[]}
    assert output_directory(EP,'zh',spec)==V
    rendered=V/'_internal/levelled'
    rendered.mkdir(exist_ok=True,parents=True)
    takes={}
    manifest=EP/'audio/_internal/x28_s33_v2.json'
    for ch in CHAPTERS:
        sc={'id':ch['id'],'title':ch['title'],'shots':[]}
        spec['scenes'].append(sc)
        for s in [x for x in S if x['scene']==ch['id']]:
            sh=dict(id=s['id'],title=s['title'],image=rel(primary(s)),note=s['point'],lines=[])
            if s['take']=='a01':sh['lead']=4.52
            if s['line']:
                k=s['take'];raw=REPO/s['wav']
                src=read(V/'_internal'/(k+'.json'))
                assert src['text']==s['line'] and src['sha256']==sha(raw)
                wav=rendered/(k+'.wav')
                samples=trimmed(raw)
                amp=min(10**(s['gain']/20),.935/np.max(np.abs(samples)))
                sf.write(wav,samples*amp,SR,subtype='PCM_24')
                seconds=len(trimmed(wav))/SR
                assert abs(seconds-s['v1']+s['v0'])<.18,k
                ix=line_id(s['speaker'],spoken(spec,s['line']))
                takes[ix]=dict(wav=rel(wav),seconds=seconds,cer=None)
                sh['lines'].append(dict(speaker=s['speaker'],text=s['line'],id=k,source=rel(raw),sha256=sha(raw),origin=s['voice_from']))
            sc['shots'].append(sh)
    from tools.hotspot_review_gate import HotspotReviewGate
    from tools.character_dialogue import CharacterDialogueReview
    HotspotReviewGate().check(EP,'pre_audio')
    HotspotReviewGate().check_speech(EP,spec)
    CharacterDialogueReview(EP).require_pass(spec)
    assert len(takes)==32
    save(manifest,spec)
    shots,total=layout(spec,takes)
    assert not [s for s in shots if s['over_max']]
    audio=mix(shots,total,V)
    save(V/'timeline.json',{'version':1,'lang':'zh','manifest':rel(manifest),'total':total,
      'note':'整秒排练，台词为镜内起止。剪辑版见 previews/g001_g002_v2，镜头已缩短，四处话音延续至下一镜。',
      'shots':[dict(s,lines=[{k:v for k,v in l.items() if k!='wav'} for l in s['lines']]) for s in shots]})
    items=[];cues=[]
    for x,s in zip(shots,S):
        assert (x['scene'],x['id'])==(s['scene'],s['id'])
        for l in x['lines']:
            cues.append(dict(t=round(x['start']+l['start'],2),end=round(x['start']+l['end'],2),text=l['text'],
                             who=l['speaker'],chapter=s['scene'],shot=s['id']))
        title=x['id']+' · '+x['title']
        items.append(dict(t=x['start'],end=x['start']+x['duration'],chapter=s['scene'],title=title,
            subtitle=s['speaker']+'：'+s['line'] if s['line'] else '无对白',detail=s.get('voice_from','静默动作'),
            badge=str(x['duration'])+' 秒',image=rel(primary(s)),note=s['point']))
    save(HERE/'rehearsal.json',dict(version=spec['audio_version'],title=TITLE+' · 整集对白排练',lang='zh',
        tagline='仅听对白。两场都按整秒留足起收，进入有声试片可查看剪短的节奏、空镜和配乐。',
        audio=rel(audio),duration=round(total+.1,2),chapters=[dict(c,t=next(x['start'] for x in shots if x['scene']==c['id'])) for c in CHAPTERS],
        items=items,cues=cues,navigation=[dict(label='看有声试片',href=HREF),dict(label='两场故事板',href=BOARD)],
        notes=[dict(title='听审提示',items=['第一场第 13、14 镜沿用两条试镜原声。其余主角对白按试镜声样经媒体服务配音，苗人头领为临时男声。','请听人物声线、停连与咬字。当前未记录人工听审。'])],
        links=[dict(label='两场故事',path=rel(EP/'木头剑.md')),dict(label='对白时间轴',path=rel(V/'timeline.json'))]))
    print('对白排练',total,'秒',len(shots),'镜',len(cues),'句')
if __name__=='__main__' and sys.argv[1:]==['audio']:sound_review()
