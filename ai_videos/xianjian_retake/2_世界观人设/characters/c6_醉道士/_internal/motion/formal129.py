"""在正式左栏逐一操作本人物发布的数据。检查实际选中、深链、图组、同步播放和下载。"""
from nav_live129 import *
from urllib.parse import urljoin
from pathlib import Path
import zipfile
rolefile=C.parent/'_internal/人物文档导航.json'
store=NAV/'permanent-full'
store.mkdir(parents=True,exist_ok=True)
BASE=C.parents[2]
pref=relative(BASE)+'/stages/continuity/library/角色/c6'
lib=local+'/asset-library?drama=xianjian_retake&category='+quote('角色')+'&subject=c6'
def encoded(p):return '/file/'+quote(relative(p),safe='')
def role_binding(entry):
    scope={k:entry[k]for k in ('folders','cards')}
    return hashlib.sha256(json.dumps(scope,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def known():
    entry=load(rolefile)[C.name]
    return entry,[BASE/folder/leaf for folder,names in entry['folders'].items() for leaf in names]
def branch(f):
    roots=[pref]
    if f.is_relative_to(C.parents[1]/'_internal/asset_library/c6'):
        return roots+[pref+'/documents/造型依据图']
    parts=f.relative_to(C).parts
    for i in range(1,len(parts)):
        pr='/'.join(parts[:i])
        if i==2 and parts[0]=='skills' and parts[1].startswith('k600'):
            q=relative(C/pr/(parts[1]+'.md'))
            if q==relative(f):return roots
            roots.append(q)
        else:roots.append(pref+'/documents/'+pr)
    return roots
def treeitem(page,key):
    return page.locator('nav.sidebar [role=treeitem][data-path="'+key+'"]')
def unfold(page,path):
    for key in branch(path):
        node=treeitem(page,key)
        node.wait_for()
        if node.get_attribute('aria-expanded')!='true':
            btn=node.locator('button.tree-disclosure')
            assert btn.count()==1,(key,node.inner_text()[:82])
            btn.click()
    leaf=treeitem(page,relative(path))
    leaf.wait_for()
    assert leaf.count()==1 and leaf.get_attribute('data-page-lifetime')=='permanent'
    return leaf
def watch(page,k,entry,files):
    f=head(k);m=page.locator('main article.motion-review')
    m.wait_for()
    card=entry['cards'][f.parent.name];v=card['version']
    shipped=status_rev(k)
    assert v=='v009' and shipped in ('v007','v008')
    assert m.locator('h1').inner_text()==NAMES[k]
    assert v in m.locator('header').inner_text()
    sources=m.locator('a').evaluate_all('es=>es.map(e=>e.href)')
    paths={ROOT/unquote(urlsplit(h).path[6:])for h in sources if urlsplit(h).path.startswith('/file/')}
    assert paths<=set(files),(paths-set(files))
    raw=m.locator('video[aria-label="原作实录"]')
    raw.wait_for()
    page.wait_for_function('()=>[...document.querySelectorAll("main article.motion-review video")].length===3&&[...document.querySelectorAll("main article.motion-review video")].every(v=>v.duration>0&&v.readyState>0&&v.videoWidth&&!v.error)')
    asset=m.locator('figure img').first
    asset.evaluate('e=>e.decode()')
    assert asset.evaluate('e=>e.naturalWidth')>960
    videos=m.locator('video').evaluate_all('es=>es.map(e=>({src:e.currentSrc,duration:e.duration}))')
    paths2=[ROOT/parse_qs(urlsplit(e['src']).query)['path'][0] for e in videos]
    assert set(paths2)<=set(files)
    assert paths2[0]==f.parent/card['reference']
    assert paths2[1].name.endswith('_Composite.mp4') and paths2[2].name.endswith('_White.mp4')
    assert abs(videos[1]['duration']-videos[2]['duration'])<.01
    for mode,path in zip(('color','white'),paths2[1:]):assert digest(outpath(shipped,k)/(mode+'.mp4'))==digest(path)
    ctrl=m.locator('.motion-compare')
    cmd=ctrl.locator('.motion-start')
    cmd.wait_for()
    control=ctrl.locator('input[type=range]')
    clock=qload(shipped,k)
    assert int(control.get_attribute('max'))==clock['last']
    cmd.click()
    page.wait_for_function('()=>[...document.querySelectorAll(".motion-compare video")].every(v=>v.currentTime>.12 && !v.error)')
    if cmd.inner_text()=='暂停':cmd.click()
    control.focus()
    control.press('End');control.press('ArrowLeft')
    page.wait_for_function('(t)=>[...document.querySelectorAll(".motion-compare video")].every(v=>v.paused&&!v.seeking&&Math.abs(v.currentTime-t)<.018&&v.readyState>=2)',arg=(clock['last']-1)/30)
    end=ctrl.locator('output').inner_text()
    control.press('Home')
    ctrl.get_by_role('button',name='下一帧',exact=True).click()
    page.wait_for_function('()=>[...document.querySelectorAll(".motion-compare video")].every(v=>v.paused&&!v.seeking&&Math.abs(v.currentTime-1/30)<.018&&v.readyState>=2)')
    first=ctrl.locator('output').inner_text()
    assert first.startswith('U1 ') and end.startswith('U'+str(clock['last']-1)+' '),(first,end)
    moments=card['moments']
    assert len(moments)>=5
    jumps=ctrl.locator('.motion-beats button')
    assert jumps.count()==len(moments)
    observed={}
    for j,(number,label) in enumerate(moments.items()):
        button=jumps.nth(j)
        assert button.inner_text().strip().replace(' ','').replace(chr(10),'')=='U'+number+label
        button.click()
        target=int(number)
        page.wait_for_function('(t)=>[...document.querySelectorAll(".motion-compare video")].every(v=>v.paused&&!v.seeking&&Math.abs(v.currentTime-t)<.017&&v.readyState>=2)',arg=target/30)
        assert button.get_attribute('aria-pressed')=='true'
        assert ctrl.locator('output').inner_text().startswith('U'+number+' ')
        pair=ctrl.locator('video').evaluate_all('vs=>vs.map(v=>Math.round(v.currentTime*30))')
        assert pair==[target,target],(k,label,pair)
        observed[number]=dict(label=label,actual=pair)
    peak=next(iter([int(x)for x in moments if x==str(clock['peak'])]),int(next(iter(moments))))
    jumps.nth(list(moments).index(str(peak))).click()
    page.wait_for_function('(t)=>[...document.querySelectorAll(".motion-compare video")].every(v=>v.paused&&!v.seeking&&Math.abs(v.currentTime-t)<.017&&v.readyState>=2)',arg=peak/30)
    ctrl.locator('.motion-beats').scroll_into_view_if_needed()
    page.screenshot(path=str(store/(k+'-'+v+'-beats.png')))
    m.locator('.motion-photos summary').click()
    total=m.locator('.motion-grid a').count()
    assert total>=15 and total==len([p for p in files if p.is_relative_to(f.parent)and p.suffix=='.png'and ('Unity'in p.parts or 'cinema' in p.parts)])
    m.get_by_role('combobox',name='全部视角').select_option(label='俯视')
    assert m.locator('.motion-grid a').count()>=1
    m.get_by_role('button',name='重置').click()
    assert m.locator('.motion-grid a').count()==total
    grid=m.locator('.motion-grid a')
    def display():
        return [(unquote(urlsplit(u).path[6:]),caption) for u,caption in grid.evaluate_all("es=>es.map(e=>[e.href,e.innerText])")]
    shown=display()
    expected={relative(p) for p in files if p.is_relative_to(f.parent) and p.suffix=='.png' and ('Unity'in p.parts or 'cinema'in p.parts)}
    assert len(shown)==len(expected)==total and {p for p,c in shown}==expected
    used={relative(f.parent/p) for p in card['signed']}
    assert used=={p for p,c in shown if '电影 · 入选'in c}
    past={p for p,c in shown if '电影 · 历史'in c}
    assert past.isdisjoint(used) and {p for p in expected if '/cinema/' in p}==used|past
    versions={}
    revisions=m.get_by_role('combobox',name='全部版本')
    for rev in ('v009','v008','v007'):
        revisions.select_option(label=rev)
        filtered=display()
        exact={p for p in expected if '/Unity/'+rev+'/' in p}
        assert len(exact)==11 and exact=={p for p,c in filtered},(k,rev)
        versions[rev]=len(filtered)
    m.get_by_role('button',name='重置').click()
    assert len(display())==len(expected)
    thumb=m.locator('.motion-grid img')
    for index in range(total):
        photo=thumb.nth(index)
        photo.scroll_into_view_if_needed();photo.evaluate('e=>e.decode()')
        assert photo.evaluate('e=>e.naturalWidth')>0
    m.locator('.motion-photos summary').click()
    link=m.locator('.motion-links a').filter(has_text='Unity 工程包')
    assert link.count()==1
    pkg=ROOT/unquote(urlsplit(link.get_attribute('href')).path[6:])
    assert pkg in files and digest(pkg)==load(M/'takes'/v/'source.json')['archiveSha']
    m.locator('h1').scroll_into_view_if_needed()
    page.screenshot(path=str(store/(k+'-'+v+'-watch.png')))
    return dict(cue=k,version=v,heading=m.locator('header').inner_text(),activeFiles=len(paths),raw=videos[0]['duration'],pair=videos[1]['duration'],photos=total,signed=sorted(used),previousFilm=sorted(past),versions=versions,first=first,seek=end,project=digest(pkg),played=True,beats=observed)
def role(pg):
    res=pg.goto(lib,wait_until='domcontentloaded')
    assert res and res.ok
    shell(pg)
    s=pg.locator('.character-summary').first
    s.wait_for(timeout=720000)
    assert '/7' in s.inner_text(),s.inner_text()
    paths=[unquote(urlsplit(h).path[6:])for h in s.locator('a').evaluate_all('es=>es.map(e=>e.href)')]
    assert len(paths)==4 and all((ROOT/p).is_file() for p in paths)
    pg.screenshot(path=str(store/'permanent-subject.png'))
    textfile(store/'summary.json',json.dumps(dict(summary=s.inner_text(),files=paths,start=now()),ensure_ascii=False,indent=2))
def run(which,shard='0/1'):
    entry,files=known()
    shard_no,shards=map(int,shard.split('/'))
    assert 0<=shard_no<shards
    binding=role_binding(entry)
    roles={head(k):k for k in SKILLS}
    def ident(f):
        card=entry['cards'].get(f.parent.name,{}) if f in roles else {}
        return dict(path=relative(f),sha=digest(f),card=card)
    def filename(f):
        return store/'visits'/(marker(dict(href=encoded(f)))+'.json')
    def needed(f):
        q=filename(f)
        if not q.is_file():return True
        a=load(q)
        return not a.get('ok') or a.get('role')!=binding or a.get('file')!=ident(f)
    def rank(f):return (0 if f in roles else 1 if f.suffix=='.md'else 2 if f.suffix=='.zip' else 3,relative(f))
    if which=='subject':group=[]
    elif which=='retry':group=sorted([f for f in files if filename(f).is_file() and not load(filename(f)).get('ok')],key=rank)
    elif which=='media':group=sorted([f for f in files if f.suffix not in ('.md','.zip')],key=rank)
    elif which=='actions':group=sorted([f for f in files if 'actions' in f.parts],key=rank)
    elif which=='all':group=sorted(files,key=rank)
    elif which=='documents':group=sorted([f for f in files if f.suffix=='.md'],key=rank)
    elif which=='archive':group=sorted([f for f in files if f.suffix=='.md' and f not in roles],key=rank)
    elif which=='sources':group=sorted(retained_sources(),key=rank)
    elif which=='assets':
        archived={ROOT/r['file'] for r in load(NAV/'targets.json')['entries'] if r['group']==9}
        group=sorted([f for f in files if f.suffix!='.md'],key=lambda f:(f not in archived,rank(f)))
    elif which=='first':
        group=[C/'交付核对.md',head('a611'),outpath(status_rev('a611'),'a611')/'white.mp4',
            head('k6001'),C.parents[1]/'_internal/asset_library/c6/base-01/card.jpg',
            M/'reviews/r04/fix/report.md',HOME_R/'baseline/teach/play.mp4',C/'motion/v009/README.md']
        assert all(f in files for f in group),[f for f in group if f not in files]
    elif which=='posted':group=[C/'交付核对.md']
    elif which=='skills':group=list(roles)
    elif which=='pages':group=sorted([f for f in files if f.suffix in ('.md','.zip')],key=rank)
    else:group=[head(s)for s in which.split(',')]
    group=[q for q in group[shard_no::shards] if needed(q)]
    print(now(),'永久入口',which,shard,len(group),flush=True)
    if not group and which!='subject':return
    with sync_playwright() as api:
        c=browser(api)
        try:
            pg=c.new_page(viewport={'width':1550,'height':940})
            pg.set_default_timeout(160000)
            pg.set_default_navigation_timeout(160000)
            def open_actor():
                pg.goto(local+encoded(C/'c6_醉道士.md'),wait_until='domcontentloaded')
                shell(pg);treeitem(pg,pref).wait_for()
            if which=='subject':role(pg);return
            open_actor()
            errs=0
            for n,f in enumerate(group):
                start=monotonic()
                proof=dict(file=ident(f),role=binding,start=now(),ok=False)
                try:
                    if pg.url=='about:blank' or not treeitem(pg,pref).count():open_actor()
                    q=unfold(pg,f)
                    proof['trail']=[treeitem(pg,key).locator('.tree-label').first.inner_text().strip() for key in branch(f)]
                    proof['entry']=q.locator('.tree-label').first.inner_text().strip()
                    q.click()
                    pg.wait_for_url(lambda u:unquote(urlsplit(u).path)=='/file/'+relative(f),wait_until='domcontentloaded')
                    pg.locator('main .markdown-view,main .media-view').first.wait_for()
                    proof['opened']=True
                    res=pg.reload(wait_until='domcontentloaded')
                    assert res and res.ok
                    shell(pg)
                    target=treeitem(pg,relative(f))
                    target.wait_for()
                    pg.wait_for_function("""p=>document.querySelector('main')?.dataset.pageLifetime==='permanent'&&[...document.querySelectorAll('nav.sidebar [role=treeitem][aria-selected=true]')].some(e=>e.dataset.path===p)""",arg=relative(f))
                    assert target.count()==1 and target.get_attribute('aria-selected')=='true'
                    assert target.get_attribute('data-page-lifetime')=='permanent'
                    assert pg.locator('nav.sidebar [role=treeitem][aria-selected=true]').count()==1
                    assert q.locator('.tree-label').first.inner_text().strip()==proof['entry']
                    proof['selection']='permanent'
                    assert pg.locator('main').first.get_attribute('data-page-lifetime')=='permanent'
                    assert unquote(urlsplit(pg.url).path)=='/file/'+relative(f)
                    proof['restored']=True
                    if f in roles:proof['panel']=watch(pg,roles[f],entry,files)
                    r=dict(file=relative(f),href=pg.url[len(local):])
                    proof['content']=inspect(pg,r)
                    if f in roles or f in [C/'c6_醉道士.md',C/'交付核对.md']:
                        pg.screenshot(path=str(store/(f.stem+'-reader.png')))
                    assert digest(f)==proof['file']['sha']
                    proof['ok']=True;errs=0
                except Exception as e:
                    errs+=1;proof.update(error=str(e)[:470],where=traceback.format_exc()[-850:],url=pg.url)
                    try:
                        pg.screenshot(path=str(store/('retry-'+filename(f).stem+'.png')),timeout=20000)
                        pg.goto('about:blank',wait_until='domcontentloaded')
                    except Exception:pass
                proof.update(end=now(),seconds=round(monotonic()-start,2))
                out=filename(f)
                if out.is_file()and load(out).get('ok'):
                    textfile(store/'history'/(out.stem+'-'+digest(out)[:12]+'.json'),read(out))
                if out.is_file()and not load(out).get('ok'):
                    textfile(store/'retry'/(out.stem+'-'+digest(out)[:12]+'.json'),read(out))
                textfile(out,json.dumps(proof,ensure_ascii=False,indent=2))
                if n<8 or n%10==0 or not proof['ok']:print(now(),n+1,f.name,proof['ok'],proof['seconds'],proof.get('error','')[:116],flush=True)
                if errs>=3:break
        finally:c.close()
if __name__=='__main__':run(sys.argv[1]if len(sys.argv)>1 else 'all',sys.argv[2] if len(sys.argv)>2 else '0/1')
