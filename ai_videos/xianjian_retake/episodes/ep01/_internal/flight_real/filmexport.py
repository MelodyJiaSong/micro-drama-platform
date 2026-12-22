from room import *
orig=z.parent/'s1_summit'
package=release/'_internal'
import copy
vid='s1_waterfall_cut.mp4'
version=release.name
movie=stage/vid
ed=read(stage/'edl.json')
items=copy.deepcopy(ed['marks'])
duration=ed['duration']
proof=read(stage/'qc.json')
speech=read(stage/'speechcheck.json')
digest=sha(movie)
assert all(not f.endswith(('.png','.jpg','.webp')) for f in ed['sources'])
assert proof['sha']==digest==speech['movie']
assert not proof['silence'] and not proof['freeze'] and not proof['black'] and proof['peak']<=-1
assert duration>85 and len(items)>=25 and len(ed['subs'])==38
assert not (release/'preview.json').exists() or read(release/'preview.json')['sha256']==digest
if (release/vid).exists():assert sha(release/vid)==digest
thumbs=package/'frames';thumbs.mkdir(exist_ok=True,parents=True)
shutil.copy2(movie,release/vid)
assert sha(release/vid)==digest
for f in ['edl.json','mix.json','zh.srt','qc.json','qc.log','speechcheck.json']:
    shutil.copy2(stage/f,package/f)
def makeitem(i):
    x=items[i];a=x['t'];b=items[i+1]['t'] if i+1<len(items) else duration
    assert b>a
    cue='　'.join(t for l,r,t in ed['subs'] if a<=(l+.2*(r-l))<b)
    thumb=thumbs/f'{x["shot"]}.webp'
    frac={'st24':.51,'st25':.6,'st7':.327,'st21':.221,'st22':.332,'st2':.43}.get(x['shot'],.44)
    ffcmd('-y','-ss',round(x['photoAt'],3),'-i',movie,'-map','0:v','-frames:v','1','-quality','94',thumb)
    assert thumb.stat().st_size>1800
    x.update(end=b,badge=f'{b-a:.2f} 秒',image=rel(thumb),subtitle=cue,note=x['detail'])
with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(makeitem,range(len(items))))

navtitle='S1 · 木头剑 · 水帘追影'
rk=orig/('waterfall_view_'+digest[:10]+'.json')
viewer=read(rk);assert sha(root/viewer['evidence'])==viewer['source']and digest in read(root/viewer['evidence'])['question']
settings=read(work/'editor.json')
assert settings['movie']==digest
page=dict(title=navtitle,tagline='第一场 · Seedance 720p · X48 B · S33 / L4 · 导演审看版',lang='zh',video=rel(release/vid),duration=duration,items=items,chapters=[dict(id='s1',t=0,title='S1 · 木头剑')],notes=[
 dict(title='第一场 · 本轮审看',items=settings['notes']),
 dict(title='本次声音',items=['《两崖之间》从第一拍起，追击转入游戏原声。客栈里用原游戏曲与《床脚那片木楔》衔接。','片内有简体中文字幕轨。']),
 dict(title='审看说明',items=settings['limitations']or['此版本等你审看，尚未锁片。'])
 ],version=version,sha256=digest,links=[dict(label='上一版 · 石林追影',href='/episode-preview?path='+rel(ep/'previews/s1_abyss_cut')),dict(label='本轮有声故事板',href='/episode-preview?path='+rel(ep/'previews/abyss_review_s1')+'&audio=1'),dict(label='动作白模',href='/episode-preview?path='+rel(ep/'previews/abyss_review_s1')+'&audio=1&view=motion'),dict(label='模型参考',href='/episode-preview?path='+rel(ep/'previews/abyss_review_s1')+'&audio=1&view=references')])
save(release/'preview.json',page)
led=[read(p) for p in [*sorted((work/'ledger').glob('*.json')),*list((work/'natural/ledger').glob('*.json'))] if not read(p).get('reused')]
save(package/'delivery.json',dict(status='pending_director_review',duration=duration,version=version,scope='ep01/s1',sha256=digest,edl_sha256=sha(package/'edl.json'),picture_sources=list(ed['sources']),preflight=rel(work/'ready.json'),pickup_preflight=rel(work/'natural/ready.json'),producer=rel(z/'cut.py'),audit=rel(work/'ledger'),successful=sum(u['status']=='stored' for u in led),reported_credits=sum(u.get('credits') or 0 for u in led),failed=[u['key'] for u in led if u['status']=='failed'],prior=rel(orig/'real_flight_action_v2.json'),additional_review=rel(rk),known=settings['limitations']))
print(rel(release),duration,digest,flush=True)
