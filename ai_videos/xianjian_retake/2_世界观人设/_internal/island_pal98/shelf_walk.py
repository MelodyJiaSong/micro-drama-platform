"""从场景背景进入选定机位，每个导航项都实点。复用一张标签页，减少重复加载。"""
import os,re,sys,json,hashlib,time,traceback
from walk_nav import *
from pathlib import Path
from datetime import datetime
from urllib.parse import quote
def stamp():return datetime.now().astimezone().isoformat(timespec='seconds')
def shot_matches(p,cam):
    p.wait_for_function("""s=>[...document.querySelectorAll('main .er-tile img')].some(a=>(new URL(a.src,location.href)).searchParams.get('path')===s)""",arg=cam['files'][0],timeout=980000)
def project_studies(p,cam,report):
    g=cam['inst']+'/'+cam['cam']
    state=L.loadfile(L.drama/'_internal/environment_surveys.json')[g]
    assert state['hash']==L.reg['buildings'][cam['inst']]['blender']['sha256']
    wanted={q['path']:q for q in state['files']}
    # ProductionCards 会在勘景图集末端追加正式的本版广角原图。也要点开并复核原件。
    row=L.reg['environments'][cam['cam']]
    view=row if row['instance']==cam['inst']else row['variants'][cam['inst']]
    wide=view['views']['广角空间总览']
    reference=next(a for a in L.reg['assets']if a['id']==wide['id'])
    assert reference['path']in cam['files']and wide['sha256']==reference['sha256']
    wanted[reference['path']]=wide
    section=p.locator('main section[aria-label="勘景对照"]')
    section.wait_for(timeout=55000)
    tiles=section.locator('button.er-proof')
    assert tiles.count()==len(wanted)>4,(tiles.count(),len(wanted))
    opened=[]
    for i in range(tiles.count()):
        box=tiles.nth(i);img=box.locator('img')
        key,size=source(img)
        assert key in wanted,(key,list(wanted)[:1])
        box.click()
        dialog=p.locator('main dialog.er-zoom[open]');dialog.wait_for(timeout=17000)
        p.wait_for_function('u=>document.querySelector("dialog.er-zoom[open] img")?.src===u',arg=img.evaluate('im=>im.src'))
        assert source(dialog.locator('img'))==(key,size)
        assert L.digest(Path(key))==wanted[key]['sha256']
        dialog.get_by_role('button',name='关闭',exact=True).click()
        dialog.wait_for(state='hidden')
        opened.append(dict(label=box.inner_text(),path=key,sha256=wanted[key]['sha256'],size=size))
    assert set(o['path']for o in opened)==set(wanted)
    report['proofs']=opened;report['hash']=state['hash']
def check_one(p,item,record,refresh):
    nav=shell(p)
    climb(nav,item['path'],record)
    record['selected']=wait_selected(p,item)
    if item['cam']:shot_matches(p,item)
    content(p,item,record,True)
    if item['cam']:project_studies(p,item,record)
    if refresh:
        r=p.reload(wait_until='domcontentloaded',timeout=178000)
        assert r.ok
        record['refresh']=wait_selected(p,item)
        if item['cam']:shot_matches(p,item)
        content(p,item,record,False)
    record['ok']=True
def home(p,name,d):
    item=dict(url=query('library',kind='background'),path=drama+'/stages/continuity/library/background')
    report=dict(**item,ok=False,fromURL=p.url,start=stamp())
    try:
        climb(shell(p),item['path'],report)
        report['clicked']=wait_selected(p,item)
        p.wait_for_function('()=>document.querySelector("main")?.innerText.includes("仙灵岛")',timeout=850000)
        report['heading']=p.locator('main').inner_text()[:350]
        p.screenshot(path=str(d/(name+'.jpg')),type='jpeg',quality=83)
        r=p.reload(wait_until='domcontentloaded',timeout=176000);assert r.ok
        report['refreshed']=wait_selected(p,item)
        p.wait_for_function('()=>document.querySelector("main")?.innerText.includes("仙灵岛")',timeout=850000)
        report['ok']=True
    except Exception:
        report['error']=traceback.format_exc()[-1300:]
        report['actual']=p.url
        try:
            report['tree']=selected(p)
            report['body']=p.locator('main').inner_text(timeout=9800)[:760]
        except Exception:pass
    report['end']=stamp()
    dump(d/(name+'.json'),report)
    print(name,report['ok'],report.get('error','')[-198:],flush=True)
def walk(d,keys,refresh=False,top=False):
    data=catalog();d.mkdir(exist_ok=True,parents=True)
    assert all(k in data or k in {r['inst']for r in data.values()} for k in keys),keys
    todo=[d0 for k in keys for d0 in data.values() if d0['key']==k or d0['inst']==k]
    assert top or todo
    log=d/'steps.jsonl'
    def event(action,**extra):
        with log.open('a',encoding='utf8')as f:
            f.write(json.dumps(dict(time=stamp(),event=action,**extra),ensure_ascii=False)+'\n')
    with sync_playwright()as rt:
        b=rt.chromium.launch(channel='chrome',headless=True)
        ctx=b.new_context(viewport={'width':1570,'height':990},accept_downloads=True)
        p=ctx.new_page()
        p.set_default_timeout(141000)
        p.on('response',lambda res:event('api',status=res.status,url=res.url) if '/api/environment-'in res.url else None)
        try:
            response=p.goto(base,wait_until='domcontentloaded',timeout=151000)
            assert response.ok
            if top:home(p,'background',d)
            for k,row in enumerate(todo):
                record=dict(**row,ok=False,start=stamp())
                dest=d/(row['key']+'.json')
                if dest.is_file():
                    old=L.loadfile(dest)
                    if old['ok']and old.get('files')==row.get('files')and old.get('hash',old.get('saved',{}).get('sha256'))==L.reg['buildings'][row['inst']]['blender']['sha256']:continue
                    dest.rename(dest.with_suffix('.'+str(time.time_ns())+'.json'))
                event('begin',key=row['key'])
                try:check_one(p,row,record,refresh)
                except Exception:
                    record['error']=traceback.format_exc()[-1040:];record['actual']=p.url
                    try:
                        record['tree']=selected(p)
                        record['body']=p.locator('main').inner_text(timeout=6000)[:750]
                    except Exception:pass
                record['end']=stamp()
                dump(dest,record);event('end',key=row['key'],ok=record['ok'])
                print(row['key'],record['ok'],len(record.get('proofs',[])),record.get('error','')[-135:],flush=True)
        finally:ctx.close();b.close()
if __name__=='__main__':
    d=Path(sys.argv[1]).resolve()
    assert any(d.is_relative_to(root/name)for name in ['review','reconciliation/navigation']),str(d)
    walk(d,[k for k in sys.argv[2:]if not k.startswith('--')],'--refresh' in sys.argv,'--background' in sys.argv)
