from editing import *
import copy
vid='s1_x48_cut.mp4'
version=release.name
movie=stage/vid
ed=read(stage/'edl.json')
items=copy.deepcopy(ed['marks'])
duration=ed['duration']
proof=read(stage/'qc.json')
speech=read(stage/'speechcheck.json')
digest=sha(movie)
assert proof['sha']==digest==speech['movie']
assert not proof['silence'] and not proof['freeze'] and not proof['black'] and proof['peak']<=-1
assert duration>120 and len(items)==36 and len(ed['subs'])==38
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
    ffcmd('-y','-ss',round(a+frac*(b-a),3),'-i',movie,'-map','0:v','-frames:v','1','-vf','scale=480:270:flags=lanczos','-quality','86',thumb)
    assert thumb.stat().st_size>1800
    x.update(end=b,badge=f'{b-a:.2f} 秒',image=rel(thumb),subtitle=cue,note=x['detail'])
with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(makeitem,range(len(items))))
navtitle='S1 · 木头剑 · X48 重拍精剪'
page=dict(title='第 1 集 · 木头剑',tagline='S1 单场重拍 · Seedance 720p · X48 精剪 · 待审，未锁片',lang='zh',video=rel(release/vid),duration=duration,items=items,chapters=[dict(id='s1',t=0,title='S1 · 木头剑')],notes=[
 dict(title='本次审片',items=['只看第一场。从林中追剑到披巾上工，36 个定位点按成片时间排列。','请留意踏剑、追击和山洞撞壁的衔接，以及他在床边起身的动作。']),
 dict(title='声音',items=['梦里保留游戏开场的风声，敲床后接游戏原曲。谈起爹娘时换入《床脚那片木楔》。','对白沿用人物声样，婶婶用 L4。“那可是江湖上出了名的鸳鸯侠侣”用同一角色此前录制的同期声。']),
 dict(title='剪辑版本',items=['本次重拍七段，洞内重剪沿用先前正式条的局部镜头与两声呼唤。整集粗剪、故事板预览和此前单场版本均保留。','尚待导演审片。'])
 ],version=version,sha256=digest)
save(release/'preview.json',page)
led=[read(p) for p in sorted((work/'ledger').glob('*.json'))]
save(package/'delivery.json',dict(status='pending_director_review',duration=duration,version=version,scope='ep01/s1',sha256=digest,edl_sha256=sha(package/'edl.json'),picture_sources=list(ed['sources']),preflight=rel(work/'ready.json'),producer=rel(work/'assemble.py'),audit=rel(work/'ledger'),successful=sum(u['status']=='stored' for u in led),estimated_credits_for_stored=sum(u.get('credits',0) for u in led if u['status']=='stored'),failed=[u['key'] for u in led if u['status']=='failed'],prior=rel(work/'audience.json'),additional_review=rel(work/'final_view.json'),known=['卡剑接跌落用切镜交代，未完整展示靴底滑脱。','木楔推至床脚，未拍到卡槽内部。']))
print(rel(release),duration,digest,flush=True)
paths=[drama/('2_世界观人设/_internal/'+name+'.json') for name in ('continuity','review_navigation')]
def gettarget(doc):
    keys=[r for r in doc['sceneCuts'] if r['id']=='s1']
    assert len(keys)==1
    assert keys[0]['path'] in [rel(ep/'previews/s1_cut_v8'),rel(release)]
    return keys[0]
def update():
    todo={}
    diff={}
    for p in paths:
        src=p.read_text(encoding='utf-8')
        doc=json.loads(src)
        target=gettarget(doc)
        if target['path']==rel(release):continue
        old=copy.deepcopy(target);start=src.index('"sceneCuts"')
        a=src.index('"'+old['title']+'"',start)
        z=src.index('"'+old['path']+'"',a)+len(old['path'])+2
        new=src[:a]+src[a:z].replace(old['title'],navtitle).replace(old['path'],rel(release))+src[z:]
        target.update(title=navtitle,path=rel(release))
        assert json.loads(new)==doc
        diff[rel(p)]=dict(before=sha(p),prior=old)
        todo[p]=new
    for p,new in todo.items():
        assert sha(p)==diff[rel(p)]['before']
        temp=p.with_suffix('.s1v8.tmp')
        original=p.read_bytes()
        temp.write_bytes(new.replace('\n','\r\n' if b'\r\n' in original else '\n').encode('utf8'))
        assert json.loads(temp.read_bytes())==json.loads(new)
        temp.replace(p)
        diff[rel(p)].update(after=sha(p))
    if diff: save(package/'navigation.json',dict(at=stamp(),movie=digest,changes=diff))
    print('nav',len(diff))
if __name__=='__main__':update()

