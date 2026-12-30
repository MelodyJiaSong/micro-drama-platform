"""逐层点击本机资产库，查原图、入口、实例实际下载。无编辑与授权操作。"""
import os,re,hashlib,datetime
from pathlib import Path
from urllib.parse import urlparse,parse_qs,unquote
from playwright.sync_api import sync_playwright
from dossier import *
from test_builds import run
INDEX='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
def parse(url):return {k:v[0]for k,v in parse_qs(urlparse(url).query).items()}
def keep_attempt(folder,slug,key):
    """只在本人明确重测失败时封存旧次，不修改已通过或已签收证据。"""
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',slug) or key not in SITES:raise ValueError(slug)
    root=(REPO/'.audit/hill_temple/web' if slug.startswith('self_')else HERE/'reviews').resolve(strict=True)
    dest=(root/slug/(key if slug.startswith('self_') else 'page'))
    if folder.resolve(strict=True)!=dest or dest.parent.resolve()!=root/slug:raise ValueError(folder)
    for n in ['seen.json','frozen.txt','audit.json','report.md']:
        if (dest.parent/n).exists():raise FileExistsError(n)
    check=dest/'checks.json'
    if not check.is_file()or load(check).get('passed'):raise RuntimeError('仅允许归档已结束的失败实测')
    for index in range(1,100):
        backup=dest.with_name(dest.name+'_failed_%02d'%index)
        if not backup.exists()and backup.parent==dest.parent:
            dest.rename(backup)
            print('保留上次失败现场',backup,flush=True)
            return
    raise RuntimeError('请检查本地服务')
def inspect(key,w,slug,snapshot=False,expected='current',open_file=True):
    doc=raw_assets(key)
    site=SITES[key]
    w.mkdir(parents=True,exist_ok=True)
    if (w/'checks.json').is_file():raise FileExistsError(w/'checks.json')
    target=WORK/'ui'/slug/key
    target.mkdir(parents=True,exist_ok=True)
    stats=dict(at=now(),key=key,node=NODES[key],instance=site,server=INDEX,notifications=not snapshot,
        home=doc['fullURL'],expected=expected,urls=[],angles=[],firstProofs=[],downloads={},errors=[],http=[],stale=[],problems=[])
    def save():dump(w/'checks.json',stats)
    def check(outcome,msg):
        if not outcome:stats['problems'].append(msg)
    with sync_playwright()as api:
        b=api.chromium.launch(channel='chrome',headless=True)
        ctx=b.new_context(viewport=dict(width=1600,height=1040),accept_downloads=True)
        page=ctx.new_page()
        # 共享机器忙时资产实查两次实测用时 304 s 和 310 s；只延长显式等待，记录真实请求和错误。
        page.set_default_timeout(660000)
        page.set_default_navigation_timeout(360000)
        def event(r,action):
            if r.resource_type not in ('document','xhr','fetch'):return
            if '/api/events' in r.url:return
            with (w/'navigation.jsonl').open('a',encoding='utf8')as f:
                f.write(json.dumps([now(),action,r.url[:260]],ensure_ascii=False)+'\n')
        page.on('request',lambda r:event(r,'start'))
        page.on('requestfinished',lambda r:event(r,'end'))
        page.on('requestfailed',lambda r:event(r,str(r.failure)))
        page.on('pageerror',lambda ex:stats['errors'].append(str(ex)[:400]))
        page.on('response',lambda r:stats['http'].append([r.url[:300],r.status]) if r.status>=400 else None)
        if snapshot:page.route('**/api/events',lambda r:r.abort())
        def evidence(name,screenshot=True):
            stats['urls'].append([name,page.url])
            if screenshot:page.screenshot(path=w/(name+'.jpg'),type='jpeg',quality=91,animations='disabled')
            (w/(name+'.txt')).write_text(page.locator('body').inner_text(),encoding='utf8')
            print(now(),name,page.url,flush=True)
        def check_no_download(name):
            count=page.locator('main a[download$=".blend"]').count()
            stats.setdefault('downloadByLevel',{})[name]=count
            check(count==0,name+'有实例外工程下载')
        def link(selector,wait=True):
            loc=page.locator(selector).first
            loc.wait_for(state='visible')
            previous=page.url;href=loc.get_attribute('href')
            if not href:raise ValueError(selector)
            loc.click()
            if wait:page.wait_for_url(lambda u: u!=previous,timeout=125000)
            return href
        def explore_tree():
            branch=page.locator('[role="treeitem"][data-path*="xianjian_retake"][data-path$="/world"]')
            branch.wait_for(state='visible',timeout=130000)
            route=branch.get_attribute('data-path')
            chain=['','/slope','/'+site,'/instance/'+site]
            if site=='temple':chain.append('/'+NODES[key])
            chain.append('/camera/'+key)
            rows=stats['leftTree']=[]
            for step in chain:
                route+=step
                node=page.locator('[role="treeitem"][data-path="'+route+'"]')
                node.wait_for(state='visible',timeout=90000)
                node.scroll_into_view_if_needed()
                level=int(node.get_attribute('aria-level'))
                if rows:check(level==rows[-1]['level']+1,'树层级断裂 '+step)
                rows.append(dict(path=route,level=level,label=node.inner_text(),selected=node.get_attribute('aria-selected')))
                if step==chain[-1]:
                    check('5/5' in node.inner_text(),'侧栏机位图计数错误')
                    evidence('01a_tree')
                    return node
                if node.get_attribute('aria-expanded')=='false':node.locator('button.tree-disclosure').click()
        def open_tile(sec,button,name,capture):
            button.scroll_into_view_if_needed()
            button.click()
            d=sec.locator('dialog[open]');d.wait_for()
            img=d.locator('img').first
            result=img.evaluate('''async e=>{await e.decode();const b=e.getBoundingClientRect();return {name:e.alt,w:e.naturalWidth,h:e.naturalHeight,display:[b.width,b.height],src:e.src}}''')
            if capture:page.screenshot(path=w/(name+'.jpg'),type='jpeg',quality=93,animations='disabled')
            check(result['w']>0 and result['display'][0]>200,'大图无法显示 '+name)
            page.keyboard.press('Escape');d.wait_for(state='hidden')
            return result
        try:
            response=page.goto(INDEX,wait_until='domcontentloaded')
            if not response or not response.ok:raise RuntimeError('资产库入口 '+str(response and response.status))
            page.locator('main a[href*="space=slope"]').first.wait_for()
            evidence('01_library')
            check_no_download('library')
            leaf=explore_tree()
            side=page.locator('aside,nav,[role="tree"]').evaluate_all('es=>es.map(e=>e.innerText.slice(0,900))')
            stats['navigation']=side
            a=page.locator('aside a[href*="space=slope"]:visible,[role=tree] a[href*="space=slope"]:visible')
            if a.count():link('aside a[href*="space=slope"]:visible,[role=tree] a[href*="space=slope"]:visible')
            else:link('main a[href*="space=slope"]')
            page.locator('main .place-grid a[href$="space='+site+'"]').first.wait_for()
            evidence('02_region')
            check(parse(page.url).get('space')=='slope','区域不符');check_no_download('slope')
            link('main .place-grid a[href$="space='+site+'"]')
            instance_link='main .place-grid a[href*="space='+site+'&instance='+site+'"]'
            page.locator(instance_link).first.wait_for()
            evidence('03_site')
            check(parse(page.url).get('space')==site and 'instance' not in parse(page.url),'地点不符')
            check_no_download('site')
            link(instance_link)
            page.locator('main .place-instance a[download$=".blend"]').first.wait_for()
            evidence('03b_instance')
            check(parse(page.url).get('instance')==site and parse(page.url).get('space')==site,'实例层不符')
            check(page.locator('main a[download$=".blend"]').count()==1,'实例下载缺失或重复')
            if site=='temple':
                link('main .place-grid a[href*="space='+NODES[key]+'"]')
                page.locator('main .place-grid a[href*="id='+key+'"]').first.wait_for()
                evidence('04_space')
                check(parse(page.url).get('instance')==site and parse(page.url).get('space')==NODES[key],'区域不符')
                check_no_download('space')
            card=page.locator('main .place-grid a[href*="id='+key+'"]').first
            card.wait_for(state='visible')
            check(parse(card.get_attribute('href'))==parse(doc['fullURL']),'网格链接不符')
            if not leaf.is_visible():leaf=explore_tree()
            leaf.click()
            page.wait_for_url(lambda url:parse(url).get('id')==key)
            sec=page.locator('section[aria-label="环境实例"]')
            sec.or_(page.get_by_role("button",name="重新读取")).first.wait_for()
            if not sec.is_visible():raise RuntimeError('环境主页服务读取失败，见现场截图与 HTTP 状态')
            sec.locator('.er-tile').first.wait_for()
            evidence('05_card')
            q=parse(page.url)
            for a,name in parse(doc['fullURL']).items():check(q.get(a)==name,'主页参数异常 '+a)
            check_no_download('home')
            stats['status']=sec.inner_text()[:770]
            stats['published']='验收完成' in stats['status']or '已验收' in stats['status']
            if expected=='current':check(stats['published'],'主页尚未验收')
            stats['title']=doc['title']
            check('7/7'in stats['status'],'七个原件未齐')
            for i,tile in enumerate(sec.locator('.er-tile').all()):
                it=open_tile(sec,tile,'06_zoom_%02d'%i,True)
                record=doc['files'].get(it['name'],{})
                if not record:stats['problems'].append('意外机位名 '+it['name'])
                else:
                    url=parse(it['src'])
                    check(url.get('path')==record['file']['path'],'原图路径不符 '+it['name'])
                    if 'v'in url:check(record['file']['sha256'].startswith(url['v']),'图片版本不符 '+it['name'])
                    check((it['w'],it['h'])==(record['photo']['width'],record['photo']['height']),'原图像素不符')
                    if url.get('path')!=record['file']['path']:stats['stale'].append(url.get('path'))
                stats['angles'].append(it)
            check({x['name']for x in stats['angles']}==set(ANG.values())and len(stats['angles'])==5,'五图未齐')
            for j,button in enumerate(sec.locator('button.er-proof:visible:enabled').all()):
                label=button.inner_text()
                if j>=2 and not any(t in label for t in ['全景','标尺','净空','对照','实机 1','实机 2','广角','俯视','方位','三更','清晨','正向']):continue
                if not button.is_visible():continue
                it=open_tile(sec,button,'07_sample_%02d'%j,j<2 or '全景' in label or '标尺' in label)
                stats['firstProofs'].append(it)
            check(len(stats['firstProofs'])>=2,'无实机或校核图可预览')
            stats['videoElements']=sec.locator('video').count()
            stats['fromHome']=link('section[aria-label="环境实例"] .er-instance')
            page.locator('main .place-instance a[download$=".blend"]').first.wait_for()
            evidence('08_instance')
            params=parse(page.url)
            check(params.get('instance')==site and params.get('space')==site,'实例类型错误')
            check(params.get('camera')==key,'实例定位未选对应机位')
            check(page.locator('main a[download$=".blend"]').count()==1,'下载入口重复或缺失')
            for ext,category,reference in [('json','layout',layout(key)),('blend','project',master(key))]:
                obj=page.locator('main .place-instance a[download$=".'+ext+'"]').first
                anchor=obj.get_attribute('href');args=parse(anchor)
                check(args.get('path')==relative(reference)and args.get('v')==sha(reference),'页面绑定旧文件 '+category)
                check(args.get('instance')==site,'下载实例有误')
                with page.expect_download(timeout=480000)as download:obj.click()
                value=download.value
                if value.failure():raise RuntimeError('下载 '+str(value.failure()))
                dest=target/(site+'.'+ext)
                value.save_as(dest)
                linkout=stats['downloads'][category]=dict(name=value.suggested_filename,href=anchor,sha256=sha(dest),size=dest.stat().st_size)
                check(linkout['sha256']==sha(reference),'下载哈希不一致 '+category)
            response=page.goto(doc['fullURL'],wait_until='domcontentloaded')
            if not response or not response.ok:raise RuntimeError('主页入口 '+str(response and response.status))
            page.locator('section[aria-label="环境实例"] .er-tile').first.wait_for()
            check('7/7'in page.locator('section[aria-label="环境实例"]').inner_text(),'直接打开主页与导航结果不同')
            evidence('09_direct',False)
        except Exception as ex:
            stats['exception']=str(ex)[:860]
            try:evidence('fail')
            except Exception:pass
            raise
        finally:
            save();b.close()
    if open_file and stats['downloads']['project']['sha256']==sha(master(key)):
        run('open_download.py',[key,target/(site+'.blend'),w/'opened.json'],slug+'_'+key+'_download',2)
        stats['opened']=load(w/'opened.json')
        stats['finished']=now()
    stats['passed']=not(stats['problems'] or stats['errors'] or stats['http'] or stats['stale'] or stats.get('exception'))and stats.get('opened',{}).get('unchanged',False)
    save();print('实测',key,stats['problems'],stats.get('passed'),flush=True)
if __name__=='__main__':
    name=sys.argv[1]
    if name.startswith('self_'):
        key=sys.argv[2]
        folder=REPO/'.audit/hill_temple/web'/name/key
    else:
        entry=Blind(name);entry.verify();key=entry.k
        folder=entry.w/'page'
        assert (entry.w/'registry.json').exists()
    if 'retry' in sys.argv:keep_attempt(folder,name,key)
    inspect(key,folder,name,'snapshot'in sys.argv,'current'if 'final'in sys.argv else'pending')
