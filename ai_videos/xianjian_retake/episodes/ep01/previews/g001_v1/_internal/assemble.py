"""Publish only the local, unapproved scene draft and its still/audio review surfaces."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from urllib.parse import quote
from decimal import Decimal, ROUND_HALF_UP

HERE=Path(__file__).resolve().parent
P=HERE.parent
EP=HERE.parents[2]
D=EP.parents[1]
REPO=next(p for p in HERE.parents if (p/'tools/audio_preview.py').exists())
rel=lambda p:p.relative_to(REPO).as_posix()
read=lambda p:json.loads(p.read_text(encoding='utf8'))
digest=lambda x:hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(path,d):
    x=json.dumps(d,ensure_ascii=False,indent=2)+'\n'
    if path.exists() and path.read_text(encoding='utf8')==x:return
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(x,encoding='utf8')

doc=read(HERE/'timeline.json')
story=read(EP/'story.json')
dry=read(EP/'audio/preview/g001_v1/timeline.json')
if story['approved_revision'] or (EP/'filming.json').is_file() and read(EP/'filming.json')['approved_revision']:
    raise SystemExit('已有确认版本，须单独新建试片')
revision=digest({'content':story['content'],'source_revision':story['source_revision']})
actions=read(HERE/'blocking.json')
cut=read(HERE/'cut.json')
assert len(actions)==len(dry['shots'])==len(doc['shots'])==len(cut)
for p,sha in doc['hashes'].items():
    assert hashlib.sha256((REPO/p).read_bytes()).hexdigest()==sha,p
manifest=D/'0_research/game_capture/_internal/G001/r01/manifest.json'
source={s['id']:s for s in read(manifest)['items']}
people={'c1':'李逍遥','c2':'李大娘'}
game='/game-capture?drama='+rel(D)+'&scene=G001'
board='/storyboard-preview?path='+rel(EP)
href='/episode-preview?path='+rel(P)+'&audio=1&screen=1'
dryurl='/episode-preview?path='+rel(EP)+'&audio=1'
def jump(ref):
    return game+'&view=items&category='+source[ref]['category']+'&item='+quote('r01/'+ref,safe='')
def at(s):return f"{s:.2f}".rstrip('0').rstrip('.')
def display(t):return float(Decimal(str(t)).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))
def when(t):return f'{int(t)//60:02}:{int(t)%60:02}'
meta=dict(id='s1',location='余杭客栈 · 李逍遥的房间',time='清晨',purpose='逍遥想躲过一次差事。婶婶问他是不是也要走，他先修好床，拿起了伙计的白手巾。')
shots=[]; cards=[]; items=[]; trace=[]; stills=set()
for n,(s,stage,take,keys) in enumerate(zip(doc['shots'],actions,dry['shots'],cut),1):
    sid=s['id']
    assert sid==take['id']==f'st{n}' and all(s[k]==v for k,v in keys.items())
    d=take['duration']
    folder=EP/'scenes/s1/shots'/sid
    original=folder/'planning'/f'{sid}_first_frame.png'
    assert rel(original)==s['views'][0]['original']
    l = take['lines'][0] if take['lines'] else {'start':1,'end':d-1}
    beats = stage['beats']
    edges = stage.get('edges', [0,l['start'],l['end'],d])
    assert len(edges) == len(beats)+1 and edges[0] == 0 and edges[-1] == d
    assert all(a < b for a,b in zip(edges,edges[1:]))
    timing='。'.join(f"{at(edges[i])}–{at(edges[i+1])}秒 {a}" for i,a in enumerate(beats))+'。'
    direction=('楼下画外，' if n==20 else '')+s['delivery']
    dialogue=f"{s['speaker']}（{direction}）：{s['line']}" if s['line'] else ''
    common={k:s[k] for k in ['id','action','blocking','camera','point']}
    common['camera']=('枕边固定机位，' if n == 3 else '客观镜头，') + common['camera']
    for field in ['action', 'blocking']:
        if field in stage:
            common[field] = stage[field]
    lighting='清晨格窗从人物侧后方给暖光，木墙反射柔和的暗部，保留肤色与亚麻纹理。'
    if n in [17,18,22]:lighting='门纸透过淡金的晨光，斜光落在朱漆与微扬的灰尘上，脸留一档柔光。'
    if n in [19,20,21]:lighting='窗格斜影越过旧地板，浅木茬受光，梯口向下渐暗，不照亮暗道深处。'
    shots.append(dict(**common,duration=d,beats=timing,cast=s['cast'],lighting=lighting,dialogue=dialogue))
    shots[-1]['action'] += ' 第 0 秒：' + stage['opening']
    facing = {17:'bg2',18:'bg2',19:'bg3',20:'bg3',21:'bg4',22:'bg2'}.get(n)
    if facing:
        shots[-1]['background']=facing
    ref=s['refs'][0]
    links=[dict(label='播放本镜 · '+when(s['t']),url=href+'&scene=s1&shot='+sid),dict(label='实机对照',url=jump(ref))]
    seen=set()
    inserts=[]
    for v in s['views']:
        stills.add(v['original'])
        if v['original'] not in seen and v['original']!=rel(original):
            inserts.append(dict(path=v['original'],at=display(v['t']-s['t']),label='补帧 '+at(v['t']-s['t'])+' 秒'))
        seen.add(v['original'])
    cards.append(dict(**common,beats=timing,duration=round(display(s['end'])-display(s['t']),2),key='ep1_s1_'+sid,
        dialogue=([dict(speaker=s['speaker'],direction=direction,text=s['line'])] if s['line'] else []),
        cast=[people[k]+('（画外）' if n==20 and k=='c2' else '') for k in s['cast']],
        image={'path':rel(original),'mtime':int(original.stat().st_mtime*1000)},
        framePrompt=rel(original.with_name(original.stem+'_prompt.txt')),shotDir=rel(folder),packPrompt='',
        sourceLinks=links, inserts=inserts,adaptation=s['change'],handleDuration=d))
    cards[-1]['blocking'] = stage['opening'] + common['blocking'] + '。'
    items.append(dict(t=s['t'],end=s['end'],chapter='s1',title=sid+' · '+s['title'],
        subtitle=(s['speaker']+('（画外）' if n==20 else '')+'：'+s['line'] if s['line'] else ''),
        badge=at(s['end']-s['t'])+' 秒',image=s['views'][0]['image'],frames=s['views'],detail=s['change'],note=s['point'],
        source=jump(ref),flag='pending'))
    trace.append(dict(shot=sid,shot_start=s['t'],shot_end=s['end'],point=s['point'],adaptation=s['change'],views=s['views'],
        references=[dict(id='r01/'+k,ms=source[k]['at_ms'],href=jump(k),label=source[k]['title']) for k in s['refs']]))
assert all(s['line'] in story['content']['text'] for s in cut)
save(EP/'filming.json',dict(content={'scenes':[dict(**meta,background='bg1',shots=shots)]},source_revision=revision,approved_revision=None))
save(EP/'_internal/source_map.json',dict(scene='G001',manifest=rel(manifest),digest=digest(read(manifest)),shots=trace))
save(EP/'storyboard/storyboard.json',dict(eyebrow='仙剑奇侠传 · 第一关 · 余杭镇',title='木头剑',version='G001 试片一稿',lang='zh',
    links=[dict(label='播放有声试片',href=href),dict(label='回到实机素材',href=game),dict(label='本场故事',path=rel(EP/'木头剑.md'))],
    notes=[f"全场 {len(stills)} 张写实静帧。卡片显示试剪时长，展开后可查走位、含起收的排练分拍与原作依据。", '画面与对白为改编。点图放大，点实机对照可回到同一处游戏素材。'],
    scenes=[dict(**meta,total=display(doc['duration']),question='这次，李逍遥从密道溜走，还是从红门下楼？',shots=cards)]))
preview=dict(kind='storyboard',title='木头剑',eyebrow='仙剑奇侠传 · 第一关 余杭镇 / G001 客栈卧房',
    tagline=f"{len(stills)} 张 Codex 静帧剪成的有声故事板。双人临时配音，可切换新配器乐和实机配乐。",
    audio=doc['tracks'][0]['path'],audioTracks=doc['tracks'],duration=doc['duration'],lang='zh',
    chapters=[dict(id='s1',title='客栈卧房',t=0)],items=items,cues=doc['cues'],
    images=[dict(path=rel(D/'2_世界观人设/characters'/k/'views'/(k+'_views.png')),caption=k.split('_')[1]+' · 试装三视图') for k in ('c1_李逍遥','c2_李大娘')]+[dict(path=rel(D/'2_世界观人设/background/yuhang/bg1_客栈卧房/bg1_客栈卧房.png'),caption='清晨卧房 · 试片空景')],
    notes=[dict(title='这场想让你看到什么',items=['逍遥把锅铲当兵器，婶婶先伸手拉他。他说起爹娘的称号，她记得的是两个人没有回来。','结尾不替他解释。看他关暗道、修床和甩手巾，能不能看出他的选择？']),
        dict(title='改编与原作',items=['保留梦话、锅铲、木工、父母、客人和密道。合并二次催促，三处拾物留在游戏档案里。','理衣领、修床和白巾代剑是试片设计。人物三视图和房间的反向视角由 Codex 补画。']),
        dict(title='声音与版本',items=['李逍遥与李大娘由媒体服务按两个临时声线配音。器乐版为本场新配，游戏版使用实录 RIX 031。','锅铲使用游戏音效 098，床脚、门与暗板暂用同一录音的剪辑代替。仅供内部试片。','这版供看表演节奏和选角造型。全剧调性、动镜、正式配音与发行均未定。'])],
    links=[dict(label='本场故事',path=rel(EP/'木头剑.md')),dict(label='试拍复盘',path=rel(D/'0_research/game_capture/试拍复盘.md'))],
    downloads=[dict(label='下载试片包',file='G001-review.zip'),dict(label='高清原图',file='G001-stills.zip')],
    navigation=[dict(label='故事板',href=board),dict(label='游戏实录',href=game),dict(label='听对白',href=dryurl)])
world=D/'2_世界观人设'
portraits=[dict(path=rel(world/'characters'/k/(k+'.png')),caption=k.split('_')[1]+' · 定妆') for k in ('c1_李逍遥','c2_李大娘')]
rooms=[dict(path=rel(world/'background/yuhang'/k/(k+'.png')),caption=label) for k,label in [('bg2_卧房朝门','卧房朝门 · 反打设计'),('bg3_密道开启','床尾机关 · 开启设计'),('bg4_密道合拢','同一机位 · 合拢设计')]]
panels=preview['images']
preview['images']=[portraits[0],panels[0],portraits[1],panels[1],panels[2],*rooms]
for photo in preview['images']:
    assert (REPO/photo['path']).is_file()
save(P/'audio_preview.json',preview)
(EP/'木头剑.md').write_text('# 木头剑\n\n余杭客栈，二楼卧房，清晨。第一场试写。\n\n'+story['content']['text']+'\n',encoding='utf8')
print('s1',len(cards),'shots',len(stills),'unique stills',sum(len(i['frames']) for i in items),'cuts',len(doc['cues']),'cues',round(doc['duration'],3),'seconds')
