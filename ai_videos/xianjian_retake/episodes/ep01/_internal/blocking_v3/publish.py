from shared import *
from markers import movies
basehash=read(work/'before_hashes.json')
previous=read(work/'published.json') if (work/'published.json').exists() else {}
for target in folders()[3:]:assert sha(target) in (basehash[rel(target)],previous.get(rel(target)))
v=read(dest/'audio_preview.json')
assert not any(read(work/'real.json').values())
assert sha(dest/'ep01_blocking_v3.mp4')==read(work/'media.json')['sha']
def localize(item,offset=0):
    d=deepcopy(item)
    for f in [d]+d.get('frames',[]):
        for attr in ['t','end']:
            if attr in f:f[attr]=round(f[attr]-offset,7)
    return d
# The cut clock is unchanged. Reuse the approved timing of the chapter and series mixes.
dirs={'s1-s6':dest}
for chapter in v['chapters']:
    sid=chapter['id']
    target=ep/'previews'/('ep01_blocking_v3_'+sid)
    last=read(ep/'previews'/('ep01_blocking_v2_'+sid)/'audio_preview.json')
    group=[x for x in v['items'] if x['chapter']==sid]
    offset=group[0]['t']
    assert abs(last['duration']-(group[-1]['end']-offset))<.001
    sound=target/'_internal/mix.wav'
    sound.parent.mkdir(parents=True,exist_ok=True)
    if not sound.exists():shutil.copyfile(root/last['audio'],sound)
    doc=dict(v,items=[localize(u,offset) for u in group],chapters=[dict(chapter,t=0)],cues=last['cues'],title=chapter['title']+' · 调度版',duration=last['duration'],audio=rel(sound))
    save(target/'audio_preview.json',doc)
    dirs[sid]=target
full=ep/'previews/arc_s1_s47_blocking_v3'
arc=read(ep/'previews/arc_s1_s47_blocking_v2/audio_preview.json')
assert abs(arc['chapters'][6]['t']-v['duration'])<.001 and arc['items'][93]['chapter']=='s7'
arc['items'][:93]=v['items']
assert len(arc['items'])==399
arc['tagline']='EP01 调度版 v3 · 下方生成参考按主表演和补拍分列 · 其余场次沿用原稿'
sound=full/'_internal/arc.m4a'
sound.parent.mkdir(parents=True,exist_ok=True)
if not sound.exists():shutil.copyfile(root/arc['audio'],sound)
arc['audio']=rel(sound)
save(full/'audio_preview.json',arc)
paths={i['chapter']+'/'+i['shot']:i['image'] for i in v['items']}
for f in folders()[3:]:
    doc=read(f)
    for entry in doc['scenePreviews']:
        if entry['id'] in dirs:entry.update(path=rel(dirs[entry['id']]),audio=entry['id']!='s1-s6')
    if f.name=='continuity.json':
        doc['preview']=rel(full)
        for group in doc['groups']:
            for c in group['cards']:
                for shot in c['shots']:
                    key=shot['scene']+'/'+shot['shot']
                    if key in paths:shot['image']=paths[key]
    else:
        for key in paths:doc.get('frameThumbs',{}).pop(key,None)
    save(f,doc)
sha.cache_clear()
save(work/'published.json',{rel(t):sha(t) for t in folders()[3:]})
print(len(v['items']),len(arc['items']),len(dirs))
