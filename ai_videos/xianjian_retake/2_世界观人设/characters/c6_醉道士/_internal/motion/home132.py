"""从首页走常驻人物树，核对交付目录及逐项卡。重名目录按完整父子路径选取。"""
from settle132 import *
import subprocess
rootpath=['AI Videos','仙剑奇侠传','1_资产库','人物资产 · 85']
def receipt(row):
    f=ROOT/row['file']
    live=received(f)
    check=load(live)
    assert check.get('ok') and check.get('selection')=='permanent' and check['file']['sha']==digest(f)
    return [*rootpath,*check['trail'],check['entry']]

def verify_record(row):
    if not checked(row,'official'):return False
    c=load(proof(row,'official'))
    if c['path']!=receipt(row) or c['test']!=digest(CHECK):return False
    if c['mode']=='--via':return c['exit']==0 and '已从左栏进入并刷新' in c['output']
    return c['mode']=='branch' and c['selected']==row['file'] and c['restored'] and c['permanent'] and c['paths']==branch(ROOT/row['file']) and c['url']==local+encoded(ROOT/row['file'])

def via(row,part):
    url=local+encoded(ROOT/row['file'])
    run=subprocess.run(['node',str(CHECK),url,'--via',' > '.join(part['path'])],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace',timeout=420)
    part.update(mode='--via',url=url,output=run.stdout[-2100:],exit=run.returncode)
    assert run.returncode==0 and '已从左栏进入并刷新'in run.stdout,run.stdout[-170:]

def by_path(page,row,part):
    f=ROOT/row['file']
    result=page.goto(local,wait_until='domcontentloaded')
    assert result.ok
    nav=shell(page)
    for i,name in enumerate(rootpath):
        item=nav.locator('[data-nav-root="AI Videos"]')if i==0 else nav.get_by_text(name,exact=True)
        item.first.wait_for()
        assert item.count()==1,name
        parent=item.locator('xpath=ancestor-or-self::*[@aria-expanded][1]')
        if parent.get_attribute('aria-expanded')!='true':
            arrow=parent.locator(':scope > button.tree-disclosure')
            (arrow if arrow.count()else parent).click()
        assert parent.get_attribute('aria-expanded')=='true'
    leaf=unfold(page,f)
    labels=[treeitem(page,x).locator('.tree-label').first.inner_text().strip() for x in branch(f)]
    labels.append(leaf.locator('.tree-label').first.inner_text().strip())
    assert rootpath+labels==part['path']
    leaf.click()
    page.wait_for_url(local+encoded(f),wait_until='domcontentloaded')
    page.locator('main .markdown-view,main .media-view').first.wait_for()
    response=page.reload(wait_until='domcontentloaded')
    assert response.ok
    shell(page)
    page.wait_for_function("""p=>document.querySelector('main')?.dataset.pageLifetime==='permanent'&&[...document.querySelectorAll('nav.sidebar [role=treeitem][aria-selected=true]')].some(e=>e.dataset.path===p)""",arg=row['file'])
    chosen=treeitem(page,row['file'])
    chosen.wait_for()
    assert chosen.count()==1 and chosen.get_attribute('aria-selected')=='true'
    assert page.url==local+encoded(f)
    assert all(treeitem(page,key).get_attribute('aria-expanded')=='true' for key in branch(f))
    part.update(mode='branch',paths=branch(f),url=page.url,restored=True,selected=chosen.get_attribute('data-path'),
        permanent=chosen.get_attribute('data-page-lifetime')=='permanent',content=inspect(page,dict(file=row['file'],href=encoded(f))))
    if row['title'].endswith('a611 门柱边讨一口 › 动作档案') or f==C/'交付核对.md':
        page.screenshot(path=str(store/('home-'+f.stem+'.png')))

def run_check(row,pg=None,tag='official'):
    f=ROOT/row['file']
    p=proof(row,tag)
    part=dict(title=row['title'],href=row['href'],file=row['file'],digest=digest(f),test=digest(CHECK),path=receipt(row),start=now(),ok=False)
    start=monotonic()
    try:
        if pg is None:via(row,part)
        else:by_path(pg,row,part)
        assert part['digest']==digest(f)
        part['ok']=True
    except Exception as exc:
        part['failure']=repr(exc)[:360]
        if pg:
            part['trace']=traceback.format_exc()[-680:]
            try:pg.screenshot(path=str(store/('home-fail-'+p.stem+'.png')))
            except Exception:pass
    if p.exists():textfile(NAV/'prior'/(p.stem+'-'+digest(p)[:16]+'.json'),read(p))
    part.update(end=now(),elapsed=round(monotonic()-start,2))
    textfile(p,json.dumps(part,ensure_ascii=False,indent=2))
    print(part['end'],part['ok'],part.get('mode',''),part['path'][-2:],part['elapsed'],part.get('failure','')[:110],flush=True)
    return part['ok']

def sweep(tags):
    items=[r for r in saved_rows()if r['group']in tags and r['group']<3]
    waiting=[r for r in items if not received(ROOT/r['file']).exists() or not load(received(ROOT/r['file'])).get('ok')]
    rows=[r for r in items if r not in waiting and not verify_record(r)]
    distinct=[r for r in rows if len(set(receipt(r)))==len(receipt(r))]
    resolve=[r for r in rows if r not in distinct]
    print('主页',len(items),'待获取常驻路径',len(waiting),'按文字路径',len(distinct),'按父子路径',len(resolve),flush=True)
    if resolve:
        with sync_playwright()as api:
            c=browser(api)
            try:
                pg=c.new_page(viewport={'width':1510,'height':965})
                pg.set_default_timeout(125000)
                pg.set_default_navigation_timeout(145000)
                errs=0
                for r in resolve:
                    if not run_check(r,pg):errs+=1
                    if errs>=2:break
            finally:c.close()
    errors=0
    for r in distinct:
        if not run_check(r):errors+=1
        if errors>=3:break
    left=[r for r in items if r in waiting or not verify_record(r)]
    print('已验',len(items)-len(left),'待验',len(left),[r['title']for r in left[:3]],flush=True)
def onsite():
    """用同一生产站逐个查实从首页进入后的正文、原图和下载，保留首次归属回执。"""
    folder=NAV/'receipts/on-site'
    folder.mkdir(parents=True,exist_ok=True)
    report=folder/'result.json'
    placement=load(NAV/'receipts/placement.json')
    assert local=='http://127.0.0.1:8766' and role_binding(known()[0])==placement['role']
    data=dict(site=local,onOfficialSite=True,script=digest(CHECK),started=now(),role=placement['role'],
              bundle=digest(ROOT/'projects/ai_video_management/apps/api/static/index.html'),pages={})
    with sync_playwright() as api:
        client=browser(api)
        try:
            pg=client.new_page(viewport={'width':1510,'height':965})
            pg.set_default_timeout(125000)
            pg.set_default_navigation_timeout(145000)
            for row in saved_rows():
                if row['group']>=3:continue
                name=row['file']
                part=dict(title=row['title'],file=name,sha=digest(ROOT/name),path=receipt(row),start=now())
                by_path(pg,row,part)
                assert part['url']==local+encoded(ROOT/name) and part['restored'] and part['permanent']
                assert part['selected']==name and name in placement['home'] and part['sha']==digest(ROOT/name)
                part.update(end=now())
                data['pages'][name]=part
                print(now(),len(data['pages']),part['path'][-1],flush=True)
        finally:client.close()
    assert set(data['pages'])==set(placement['home']) and role_binding(known()[0])==data['role']
    assert data['script']==digest(CHECK)
    data.update(end=now())
    if report.exists():textfile(NAV/'prior'/('onsite-'+digest(report)[:16]+'.json'),read(report))
    textfile(report,json.dumps(data,ensure_ascii=False,indent=2))

if __name__=='__main__':
    if '--onsite' in sys.argv:onsite()
    else:sweep(set(map(int,sys.argv[1].split(',')))if len(sys.argv)>1 else {0,1,2})
