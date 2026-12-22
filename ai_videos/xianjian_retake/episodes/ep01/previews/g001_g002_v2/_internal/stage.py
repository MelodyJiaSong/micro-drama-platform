"""Prepare shot sources, typed prompts, original-selection references and lightweight playback copies."""
from produce import *
F=snapshot()
S2ST16=primary(S[37])
REJECT=HERE/'superseded/s2_st16_before_continuity.png'
F[rel(S2ST16)]='06fe01d3cf7cd9af8632b039ebca5a28c9a9dd85ee34322edaacc398d8662d0d'
C=HERE/'changes.json'
def known():
    return read(C) if C.exists() else {}
def write_as(p,v):
    if isinstance(v,str):data=(v.rstrip()+'\n').encode('utf8')
    else:data=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf8')
    base=known()
    if p.is_file():
        if p.read_bytes()==data:return
        assert sha(p) in [F.get(rel(p)),base.get(rel(p))],p
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_name(p.name+'.next')
    tmp.write_bytes(data)
    tmp.replace(p)
    base[rel(p)]=sha(p)
    save(C,base)
def lock_actor():
    for ch,variant in ACT.items():
        d=CHAR/ch
        base=d/variant
        prefix=variant.split('_')[0]
        mapping={d/(ch+'.png'):base/(variant+'.png'), d/(ch+'_turntable.mp4'):base/(variant+'_turntable.mp4')}
        for suffix in ('_front.png','_side.png','_back.png','_views.png','_audio.mp3'):
            mapping[d/'views'/(ch+suffix)]=base/(prefix+suffix)
        for target,source in mapping.items():
            ensure_file(target,source,F)
        code=variant.split('_')[1]
        md=d/(ch+'.md')
        intro=old(md).read_text('utf8').strip().split('\n\n')
        intro[1]+=f' · [{code} 试镜]({variant}/{variant}_turntable.mp4) · [声样](views/{ch}_audio.mp3) · [选角卡]({variant}/{variant}.md)'
        if code=='X28':
            intro[2]='两场试片选用 X28。眉直、眼尾微挑，颌缘收窄，笑时露出一点顽皮。炭蓝布高束马尾，额前碎发略乱。浅麻交领，窄棕里领，卷袖到小臂，深色腰带和绑腿，脚穿布鞋。'
            intro[3]='梦醒时白巾还挂在门里，腰间没有剑。离开卧房前把镶灰蓝窄纹的白巾甩上右肩，到楼下仍搭在同一肩。收钱后袋藏在腰间，红绳从手里垂下一小截。'
            intro[4]='正、侧、背三张取自同一条六秒的试镜。第 1 场第 14 镜保留原声，其余对白按这个声样试配。'
        else:
            intro[2]='两场试片选用 S33。两颊饱满，下巴圆润，眼角有笑纹。木簪低髻，银色耳钉。灰米色交领上衣、紫褐短褂、靛灰布裙、黑布鞋。'
            intro[3]='早晨进房带木柄铁锅铲。见侄儿摔下床先拉人，抹平他的衣领才问起爹娘。转身朝客人开口，眉头一下松开。楼下催促时，她已回到柜台后。'
            intro[4]='试镜转到后侧便收了。正面和侧面来自原片，正背面按同场帧补画。第 1 场第 13 镜保留原声，其余对白按这个声样试配。'
        write_as(md,'\n\n'.join(intro))
def archive_old():
    def frozen_path(path):
        if isinstance(path,dict):return {k:frozen_path(v) for k,v in path.items()}
        if isinstance(path,list):return [frozen_path(v) for v in path]
        if isinstance(path,str) and path in F and (REPO/path).is_relative_to(D):
            return rel(old(REPO/path))
        return path
    pilot=frozen_path(read(old(V1/'audio_preview.json')))
    pilot['eyebrow']='旧版存档 · G001 初次选角'
    pilot['navigation']=[dict(label='旧版故事板',href='/storyboard-preview?path='+rel(V1)),
                         dict(label='新版两场试片',href=HREF),dict(label='原作素材',href=GAME+'G001')]
    write_as(V1/'audio_preview.json',pilot)
    sb=frozen_path(read(old(EP/'storyboard/storyboard.json')))
    sb['links']=[dict(label='旧版初剪',href='/episode-preview?path='+rel(V1)+'&audio=1&screen=1'),dict(label='新版故事板',href=BOARD)]
    for sc in sb['scenes']:
        for s in sc['shots']:
            s['shotDir']=rel(old(REPO/s['shotDir']))
            s['image']['mtime']=int((REPO/s['image']['path']).stat().st_mtime*1000)
    write_as(V1/'storyboard/storyboard.json',sb)
def sources():
    manifest=HERE/'art-inputs.json'
    if manifest.exists():return read(manifest)
    # A successful client call prints just its received file path. Failed attempts cannot supply a prompt.
    jobs={}
    for q in A.glob('queue-*.json'):
        for j in read(q):
            log=A/('codex-'+j['key']+'.log')
            if not log.exists():continue
            line=log.read_text('utf8',errors='replace').strip()
            if '\n' in line or not line.lower().endswith('.png') or 'sdk_outputs' not in line:continue
            assert j['out'] not in jobs,j
            jobs[j['out']]=j
    out={}
    for s in S:
        for _,x in s['art']:
            src=REPO/x
            if x in jobs:
                j=jobs[x]
                prompt=(REPO/j['p']).read_text('utf8').strip()
                metadata=dict(prompt=prompt,key=j['key'],refs=[dict(path=r,sha256=sha(REPO/r)) for r in j['refs']])
            else:
                assert x in F and sha(src)==F[x],x
                metadata=dict(key='g001_v1',prompt=pmp(src).read_text('utf8').strip() if pmp(src).exists() else '',refs=[])
            out[x]=dict(sha256=sha(src),**metadata)
    save(manifest,out)
    return out
def webp(args):
    src,dest=args
    if not dest.is_file():
        dest.parent.mkdir(exist_ok=True,parents=True)
        subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(src),'-frames:v','1','-c:v','libwebp','-quality','89',str(dest)],check=True)
    with Image.open(src) as raw,Image.open(dest) as web:
        assert web.size==raw.size
        assert abs(web.width/web.height-16/9)<.01,src
        web.load()
    return rel(dest),sha(dest)
def stage():
    jobs=sources()
    if not REJECT.exists():
        assert sha(S2ST16)==F[rel(S2ST16)]
        ensure_file(REJECT,S2ST16,F)
    assert sha(REJECT)==F[rel(S2ST16)]
    jobs_to_do=[];work={};timeline=[];keys=set();stills={}
    for s in S:
        sid=s['id'];sc=s['scene']
        primary_img=primary(s)
        prefix=sc+'_'+sid
        views=[]
        for i,(offset,x) in enumerate(s['art']):
            src=REPO/x;job=jobs[x]
            assert sha(src)==job['sha256'],src
            if x not in stills:
                dest=primary_img if i==0 else primary_img.parent/'inserts'/(sid+'_cut'+str(i)+'.png')
                if i>0 and src.parent==dest.parent:dest=src
                assert not dest.exists() or sha(dest) in (F.get(rel(dest)),job['sha256']),dest
                assert dest not in keys
                keys.add(dest)
                stills[x]=dest
                if i==0:assert job['prompt'],src
                jobs_to_do.append((src,dest,job['prompt']))
            dest=stills[x]
            fingerprint=job['sha256'][:12]
            proxy=P/'frames'/(prefix+'_'+fingerprint+'.webp')
            work[rel(dest)]=(src,proxy)
            dt=float(offset)
            t=round(s['t']+dt if dt>=0 else s['end']+dt,4)
            assert s['t']<=t<s['end'] and (not views or t>views[-1]['t'])
            views.append(dict(t=t,image=rel(proxy),original=rel(dest)))
        assert views[0]['original']==rel(primary_img)
        timeline.append(dict(scene=sc,id=sid,views=views))
    assert len(work)==len(keys)==len(stills)==60
    print('Verified',len(work),'sources',flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        hashes=dict(pool.map(webp,work.values()))
    save(HERE/'frames.json',dict(media=hashes,shots=timeline,originals={rel(dest):dict(input=x,sha256=jobs[x]['sha256']) for x,dest in stills.items()}))
    archive_old()
    lock_actor()
    for src,dest,prompt in jobs_to_do:
        ensure_file(dest,src,F)
        if prompt and dest!=src or prompt and not pmp(dest).exists():
            write_as(pmp(dest),prompt)
    print('Installed',len(work),'stills, X28 & S33. Older edition preserved.')
if __name__=='__main__':stage()
