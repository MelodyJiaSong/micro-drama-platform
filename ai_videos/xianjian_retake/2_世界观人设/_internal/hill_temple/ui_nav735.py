"""只检测十里坡资产库内的实例、机位和常驻验收页。"""
from navigation730 import *
import hashlib,os
DRAFT=HERE.parent.parent/'background/十里坡及山神庙_分项验收.md'
LABEL='十里坡及山神庙 · 验收与交接'
DOCUMENT='/file/'+quote(DRAFT.relative_to(REPO).as_posix(),safe='')
BROWSER=REPO/'projects/ai_video_management/apps/ui/scripts/check-navigation.mjs'
SCOPE=('hill','temple','shrine_hall','hill_instance','temple_instance')
SITE_LABELS=dict(hill='十里坡山径',temple='十里坡山神庙')
HEAD='十里坡及山神庙'
SPACE_COUNT=len(json.loads((HERE.parents[2]/'_internal/environment_spaces.json').read_bytes())['nodes'])
DEFROOT=f'AI Videos > 仙剑奇侠传 > 1_资产库 > 场景背景 · {SPACE_COUNT} 空间 > 仙剑世界 > 十里坡'
SHORTS=dict(hill='山径五向',temple='外坪五向',shrine_hall='正殿五向',hill_instance='山径工程与布局',temple_instance='庙宇工程与布局')
def filehash(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def paths():
    reg=json.loads((HERE.parents[2]/'_internal/asset_registry.json').read_text('utf8'))
    home=reg['environments']
    paths={}
    for site,name in SITE_LABELS.items():
        paths[site+'_instance']=DEFROOT+' > '+name+' > 基准 · 实例'
    for k,title in TITLES.items():
        site='hill' if k=='hill' else 'temple'
        c=home[k]
        assert c['card']==k and c['areaTitle']==title and c['instance']==site
        if c['title']==title:
            # 旧版的房间和机位同名，靠完整层级和导航 URL 双重校验。
            before=json.loads((HERE/'m08/registration/pending.json').read_bytes())
            assert c==before['homes'][k]
        else:
            assert '五向'in c['title'],c['title']
        paths[k]=paths[site+'_instance']+(' > '+title if k!='hill'else '')+' > '+c['title']
    return paths
def official(folder,keys):
    target=folder/'cli';target.mkdir(parents=True,exist_ok=False)
    failed=[]
    for k in keys:
        if k=='doc':
            assert DRAFT.is_file()
            url,mode,path=ORIGIN+DOCUMENT,'--via',DEFROOT+' > '+LABEL
        else:
            url,mode,path=PAGES[k][1],'--via',paths()[k]
        args=['node',BROWSER.relative_to(REPO).as_posix(),url,mode,path]
        record=dict(key=k,argv=args,start=stamp(),inspector=filehash(BROWSER))
        print('管理站检查',k,path,flush=True)
        x=subprocess.run(args,cwd=REPO,capture_output=True)
        record.update(end=stamp(),exit=x.returncode,stdout=x.stdout.decode('utf8','replace'),stderr=x.stderr.decode('utf8','replace'))
        (target/(k+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=1),'utf8')
        print(k,record['stdout'],record['stderr'][-485:],flush=True)
        if x.returncode:failed.append(k)
    if failed:raise RuntimeError(failed)
def compare(browser,folder):
    target=folder/'doc';target.mkdir(parents=True,exist_ok=False)
    rec=dict(start=stamp(),page=DOCUMENT,title=LABEL,source=filehash(DRAFT),errors=[],checks=[],passed=False)
    context=browser.new_context(viewport=dict(width=1512,height=940))
    page=context.new_page()
    # 本轮只隔离文件更改通知。正文、树、媒体使用管理站真实请求。
    page.route('**/api/events',lambda r:r.abort())
    rec['notifications']=False
    page.set_default_timeout(240000)
    page.on('response',lambda res:rec['errors'].append([res.status,res.url])if res.status>=400 else None)
    page.on('pageerror',lambda err:rec['errors'].append(str(err)[:280]))
    try:
        assert page.goto(ORIGIN,wait_until='domcontentloaded').ok
        nav=view(page)
        toggle=nav.locator('[data-nav-root="AI Videos"]')
        if toggle.get_attribute('aria-expanded')!='true':toggle.click()
        for part in ['ai_videos/xianjian_retake',NAV+'/library',NAV+'/library/background',NAV+'/library/background/world',TREE[:-1]]:
            group=nav.locator('[role="treeitem"][data-path="'+part+'"]')
            group.wait_for()
            if group.get_attribute('aria-expanded')!='true':
                arrow=group.locator(':scope > button.tree-disclosure')
                (arrow if arrow.count() else group).click()
        def entry():return view(page).locator('[role="treeitem"][data-path="'+DRAFT.relative_to(REPO).as_posix()+'"]')
        a=entry();a.wait_for()
        assert a.count()==1 and LABEL in a.inner_text()
        a.scroll_into_view_if_needed()
        page.screenshot(path=target/'directory.jpg',quality=86)
        a.click()
        page.wait_for_url(lambda url:canonical(url)==canonical(ORIGIN+DOCUMENT))
        for step in ('opened','reloaded'):
            if step=='reloaded':assert page.reload(wait_until='domcontentloaded').ok
            e=entry();e.wait_for()
            assert e.get_attribute('aria-selected')=='true' and e.count()==1
            assert not view(page).locator('.temporary-nav a[href="'+DOCUMENT+'"]').count()
            assert canonical(page.url)==canonical(ORIGIN+DOCUMENT)
            main=page.locator('main')
            main.locator('h1').filter(has_text=HEAD).first.wait_for()
            md=main.locator('.markdown-view').first
            md.wait_for()
            text=md.inner_text()
            assert all(s in text for s in ['十里坡山径','山神庙外坪','山神庙正殿','开档命令','独立审查','空间与状态交接','固定物','复测'])
            assert not md.locator('.broken-link,[title="图片不在可见资料中"]').count()
            links=md.locator('a[href]').evaluate_all('els=>els.map(e=>({label:e.innerText,href:e.href}))')
            for key in SCOPE:
                matches=[x for x in links if canonical(x['href'])==canonical(PAGES[key][1])]
                assert len(matches)==1 and matches[0]['label']==SHORTS[key],(key,links[:9])
            assert len(links)==len(SCOPE),links
            assert md.locator('pre').count()>=3
            images=md.locator('img')
            n=images.count()
            assert n>=39,n
            e.scroll_into_view_if_needed()
            page.screenshot(path=target/(step+'.jpg'),quality=86)
            state=dict(step=step,url=page.url,selected=e.get_attribute('aria-selected'),links=links,media=[],lifetime=main.get_attribute('data-page-lifetime'))
            assert state['lifetime']=='permanent',state
            rec['checks'].append(state)
            for j in range(n):
                obj=images.nth(j)
                # 同站点写入新资料时 Markdown 节点可被重新挂载，必须测到当前可见节点。
                for turn in range(4):
                    obj.scroll_into_view_if_needed()
                    obj.wait_for(state='visible',timeout=30000)
                    im=obj.evaluate('''async x=>{try {await x.decode()} catch(e){if(!x.isConnected)return {attached:false};throw e}
                        await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                        let b=x.getBoundingClientRect();return {attached:x.isConnected,name:x.alt,url:x.src,w:x.naturalWidth,h:x.naturalHeight,width:b.width}}''')
                    if im['attached'] and im['width']>=120:break
                assert im['attached'],im
                assert im['name'] and im['w']>0 and im['h']>0 and im['width']>=120,im
                u=urlsplit(im['url'])
                param=dict(parse_qsl(u.query));f=REPO/param['path']
                assert u.path=='/api/media'and f.is_file() and param['v']==filehash(f)[:16],im
                state['media'].append(im)
                if j in (3,17,n-1) and step=='opened':
                    page.screenshot(path=target/('view%02d.jpg'%j),quality=87)
            print(step,len(links),'个正式入口',n,'张原图全部解码',flush=True)
            assert not rec['errors'],rec['errors'][:4]
        assert filehash(DRAFT)==rec['source']
        rec['passed']=True
    except Exception:
        import traceback
        rec['error']=traceback.format_exc()[-1650:]
        try:
            page.screenshot(path=target/'failure.jpg',quality=84,timeout=10000)
            (target/'failure.txt').write_text(page.locator('main').inner_text(timeout=4000),'utf8')
        except Exception:pass
        raise
    finally:
        rec['end']=stamp()
        (target/'result.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),'utf8')
        context.close()
def run():
    action,tag,*keys=sys.argv[1:]
    assert re.fullmatch('[a-z0-9_-]+',tag)
    folder=ROOT/tag
    if action=='cli':
        official(folder,keys or SCOPE)
        return
    if action=='paths':
        print(ORIGIN+DOCUMENT,LABEL)
        for k,p in paths().items():print(k,p,PAGES[k][1])
        return
    assert action in ('doc','visit')
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True,timeout=180000)
        try:
            if action=='doc':compare(b,folder)
            else:
                failures=[]
                for k in keys or SCOPE:
                    try:
                        log=inspect(b,k,folder)
                        assert all(s['selection']=='true' and s['lifetime']=='permanent'for s in log['states'])
                        assert not log['events'],log['events'][:3]
                    except Exception as err:
                        print(k,'未通过',str(err)[:240],flush=True)
                        failures.append(k)
                if failures:raise RuntimeError(failures)
        finally:b.close()
if __name__=='__main__':run()
