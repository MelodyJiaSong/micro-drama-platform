"""仅验本组。每个目标从新的浏览器上下文起步，走左栏，实点大图，刷新后复核地址及选中项。"""
from nav_probe import *
import ledger as L
from datetime import datetime
from urllib.parse import unquote
from hashlib import sha256
import re,traceback
from pathlib import PurePosixPath
TOP=('Eval Suite','审查单','工作流','AI Videos','_transient')
def catalog():
    nodes=L.loadfile(L.drama/L.ar.SPACES)['nodes']
    rows={}
    for inst,room,title,cams in L.sites():
        site=L.official(inst)
        path=drama+'/stages/continuity/library/background/world/isles/'+site+'/instance/'+inst
        k=inst+'@instance'
        rows[k]=dict(key=k,path=path,url=query('library',kind='background',space=site,instance=inst),inst=inst,cam=None,title=nodes[site]['title'])
        parts=[]
        while room!=site:
            parts.insert(0,room)
            room=nodes[room]['parent']
        for cam in cams:
            d=L.reg['environments'][cam];k=inst+'@'+cam
            want=[L.file(L.key_of(inst,cam),v).resolve().relative_to(Path.cwd()).as_posix() for v in L.directions]
            rows[k]=dict(key=k,path='/'.join([path,*parts,'camera',cam]),url=query(d['deck'],id=cam,instance=inst),inst=inst,cam=cam,title=d['title'],files=want)
    assert len(rows)==55 and len({r['url']for r in rows.values()})==len(rows)
    return rows
def shell(p):
    nav=p.locator('nav.sidebar')
    nav.wait_for()
    assert nav.count()==1 and not p.locator('main :is(.gc-sidebar,.shop-sellers,.map-regions-tree,.gm-list,.asset-lib aside,[data-nav-root],nav.sidebar)').count()
    assert tuple(nav.locator('[data-nav-root]').evaluate_all('ls=>ls.map(e=>e.dataset.navRoot)'))==TOP
    return nav
def climb(nav,path,rec,leaf=None):
    # 不触发标题相同的其他栏项，使用同一行的真实展开按钮和标签。
    select=lambda name:nav.locator('[role=treeitem][data-path="'+name+'"]')
    tokens=path.split('/');rec['clicks']=[]
    if leaf:tokens.append(leaf)
    for i in range(len(tokens)):
        name=leaf if leaf and i+1==len(tokens)else '/'.join(tokens[:i+1])
        if name.endswith(('/stages','/continuity','/instance','/camera')):continue
        t=select(name)
        if i==0 and not t.count():t=nav.locator('[data-nav-root="AI Videos"]')
        t.wait_for(timeout=390000)
        assert t.count()==1,(name,t.count())
        rec['clicks'].append([name,t.inner_text().strip()])
        if i+1<len(tokens):
            if t.get_attribute('aria-expanded')!='true':
                arrow=t.locator(':scope > button.tree-disclosure')
                (arrow if arrow.count() else t).click()
        else:t.locator('.tree-label').click()
def open_document(nav,leaf,rec):
    climb(nav,drama+'/stages/continuity/library/background/world/isles',rec,leaf)
def permanent_row(nav,leaf,label):
    item=nav.locator('[role=treeitem][data-path="'+leaf+'"][aria-selected=true][data-page-lifetime=permanent]')
    item.wait_for(state='attached',timeout=180000)
    assert item.count()==1 and nav.locator('[role=treeitem][aria-selected=true]').count()==1
    assert item.locator('.tree-label').inner_text().strip()==label
    branch=nav.locator('[data-path="'+drama+'/stages/continuity/library/background/world/isles"]')
    assert branch.count()==1 and branch.get_attribute('aria-expanded')=='true'
    assert int(item.get_attribute('aria-level'))==int(branch.get_attribute('aria-level'))+1
    return item
def wait_selected(p,row):
    p.wait_for_url(lambda u:same(str(u),row['url']),timeout=70000)
    nav=shell(p)
    t=nav.locator('[aria-selected="true"][data-path="'+row['path']+'"]')
    t.wait_for(timeout=580000)
    assert t.count()==1 and nav.locator('[role=treeitem][aria-selected=true]').count()==1
    assert t.get_attribute('data-page-lifetime')=='permanent'
    return selected(p)[0]
def source(image):
    image.scroll_into_view_if_needed()
    image.evaluate('async im=>{await im.decode()}')
    src,size=image.evaluate('im=>[im.currentSrc||im.src,[im.naturalWidth,im.naturalHeight]]')
    assert min(size)>0
    key=dict(parse_qsl(urlparse(src).query)).get('path',unquote(urlparse(src).path))
    return key,size
def content(p,row,rec,preview):
    main=p.locator('main')
    if row['cam']:
        tiles=main.locator('.er-tile')
        p.locator('main .er-tile,main [role=alert]').first.wait_for(timeout=780000)
        if main.get_by_role('button',name='重新读取').count():
            main.get_by_role('button',name='重新读取').first.click()
        tiles.nth(4).wait_for(timeout=680000)
        assert tiles.count()==5
        items=[]
        for ix in range(5):
            tile=tiles.nth(ix)
            key,size=source(tile.locator('img'))
            assert key in row['files'],(key,row['files'])
            assert min(size)>=720 and max(size)>=1280
            if preview:
                tile.click()
                dialog=main.locator('dialog.er-zoom[open]')
                dialog.wait_for()
                big=dialog.locator('img')
                p.wait_for_function('src=>document.querySelector("dialog.er-zoom[open] img")?.src===src',arg=tile.locator('img').evaluate('im=>im.src'))
                assert source(big)==(key,size)
                dialog.get_by_role('button',name='关闭',exact=True).click()
                dialog.wait_for(state='hidden')
            items.append([tile.inner_text(),key,size])
        assert set(i[1]for i in items)==set(row['files'])
        rec['opened'if preview else 'reloaded']=items
        rec['studies']=main.locator('[aria-label="Blender 机位对照"] button.er-proof').count()
    else:
        dl=main.locator('a[download="'+row['inst']+'.blend"]').first
        dl.wait_for(timeout=780000)
        rec['download']=dl.get_attribute('href')
        rec['downloadTitle']=dl.inner_text()
        assert rec['download']
        if preview:
            model=L.root/L.versions()[row['inst']]/(row['inst']+'.blend')
            with p.expect_download(timeout=380000)as dl_file:dl.click()
            done=dl_file.value
            temp=done.path()
            assert done.suggested_filename==model.name and temp and temp.stat().st_size==model.stat().st_size
            rec['saved']=dict(name=done.suggested_filename,bytes=temp.stat().st_size,sha256=L.digest(temp))
            assert rec['saved']['sha256']==L.digest(model)
            done.delete()
    rec['heading']=main.inner_text()[:270]
    assert same(p.url,row['url'])
def single(b,r,d):
    dest=d/(r['key']+'.json')
    rec=dict(**r,ok=False,start=datetime.now().astimezone().isoformat())
    ctx=b.new_context(viewport={'width':1680,'height':982},accept_downloads=True)
    p=ctx.new_page();p.set_default_timeout(138000)
    rec['responses']=[]
    start=time.monotonic()
    def timed(res):
        if '/api/environment-' in res.url or res.request.resource_type=='document':
            rec['responses'].append([round(time.monotonic()-start,2),res.status,res.url])
            print(r['key'],rec['responses'][-1][:2],res.url.split('?')[0],flush=True)
    p.on('response',timed)
    try:
        response=p.goto(base,wait_until='domcontentloaded',timeout=135000)
        assert response.ok,response.status
        climb(shell(p),r['path'],rec)
        rec['selected']=wait_selected(p,r)
        content(p,r,rec,True)
        response=p.reload(wait_until='domcontentloaded',timeout=145000)
        assert response.ok,response.status
        rec['refresh']=wait_selected(p,r)
        content(p,r,rec,False)
        rec['ok']=True
    except Exception as e:
        rec['urlAtFailure']=p.url;rec['problem']=traceback.format_exc()[-1500:]
        try:
            rec['main']=p.locator('body').inner_text(timeout=3800)[-1300:]
            rec['actual']=selected(p)
            rec['visible']=p.locator('nav.sidebar [role=treeitem]').evaluate_all('ls=>ls.filter(el=>el.dataset.path.includes("xianjian_retake")).slice(0,140).map(e=>[e.dataset.path,e.innerText])')
        except Exception:pass
    finally:
        rec['end']=datetime.now().astimezone().isoformat()
        dump(dest,rec);ctx.close()
    print(r['key'],rec['ok'],rec.get('problem','')[-145:],flush=True)
    return rec['ok']
def run(tag,filters):
    d=root/'reconciliation'/'navigation'/tag;d.mkdir(parents=True,exist_ok=True)
    data=catalog();dump(d/'index.json',data)
    todo=[r for name,r in data.items() if not filters or name in filters or r['inst'] in filters]
    assert todo
    with sync_playwright()as rt:
        b=rt.chromium.launch(channel='chrome',headless=True)
        failed=0
        for r in todo:
            dest=d/(r['key']+'.json')
            if dest.exists():
                old=json.loads(dest.read_bytes())
                if old.get('ok') and old.get('files')==r.get('files') and old.get('url')==r['url'] and old.get('path')==r['path']:
                    if r['cam'] or old.get('saved',{}).get('sha256')==L.reg['buildings'][r['inst']]['blender']['sha256']:continue
                dest.rename(d/(dest.stem+'.'+str(time.time_ns())+'.json'))
            ok=single(b,r,d)
            failed=0 if ok else failed+1
            if failed>=3:break
        b.close()
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
