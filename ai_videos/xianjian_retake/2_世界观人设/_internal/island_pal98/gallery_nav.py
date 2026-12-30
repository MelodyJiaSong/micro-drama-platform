"""从资产库点入常驻勘景页并逐个检测可达性与原始内容。"""
from walk_nav import *
import gallery_index as gi
import hashlib
from datetime import datetime
from urllib.parse import urlencode
from pathlib import Path
from collections import Counter
label='勘景对照'
route='/xianjian-island-98/index.html'
url=base+route
leaf='projects/ai_video_management/apps/ui/public'+route
proof=root/'reconciliation/navigation'
wire={}
def received(r):
    if '/api/media?path='in r.url and r.ok:wire[r.url]=r
def enter(p,rec):
    open_document(shell(p),leaf,rec)
def ready(p):
    p.wait_for_url(url,timeout=230000)
    p.locator('#desk').wait_for(timeout=530000)
    assert p.locator('iframe').count()==1 and not p.locator('nav.sidebar').count()
    frame=p.frame_locator('#project-navigation')
    side=shell(frame)
    item=permanent_row(side,leaf,label)
    assert p.locator('#sets option').count()==13 and p.locator('#directions button').count()==5
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
    assert p.locator('#status').is_hidden(),p.locator('#status').inner_text()
    return item.get_attribute('data-path')
def thumb(p,selector,ref,results,frames):
    tile=p.locator(selector)
    assert tile.count()==1,(selector,tile.count())
    assert tile.get_attribute('data-sha')==ref['sha256']
    expected=ref['path']
    a,size=source(tile.locator('img'));assert a==expected and min(size)>=540,(a,size,expected)
    tile.click()
    d=p.locator('#zoom[open]');d.wait_for()
    assert source(d.locator('#big'))==(a,size)
    assert ref['sha256']in d.locator('#meta').inner_text()
    src=d.locator('#big').get_attribute('src')
    if src not in frames:
        key=base+src
        body=None
        if key in wire:
            try:body=wire.pop(key).body()
            except Exception:pass
        if body is None:
            for trial in range(3):
                try:
                    # 已实际点击并在弹窗内解码。浏览器可能用缓存，单独校验此同源地址，不在驱动中缓存大图。
                    from urllib.request import urlopen
                    assert key.startswith(base+'/api/media?path=')
                    with urlopen(key,timeout=390) as resp:
                        assert resp.status==200 and resp.url==key
                        body=resp.read()
                    if body:break
                except Exception:
                    if trial==2:raise
        assert body and hashlib.sha256(body).hexdigest()==ref['sha256'],src
        frames[src]=ref['sha256']
    if not results:
        d.locator('#scale').click();assert d.locator('#size').get_attribute('class')=='full'
        p.keyboard.press('ArrowRight')
        assert source(d.locator('#big'))[0]!=a
        p.keyboard.press('ArrowLeft');assert source(d.locator('#big'))[0]==a
        p.keyboard.press('Escape')
    else:d.locator('#close').click()
    d.wait_for(state='hidden')
    results.append([a,size])
def visit(b,tag,filters):
    desc=L.loadfile(gi.dest);targets=catalog()
    f=proof/(tag+'.json')
    assert not f.exists()
    data=dict(ok=False,created=datetime.now().astimezone().isoformat(),url=url,source=L.digest(gi.dest),opened={},hrefs=[],tested={},code=L.loadfile(proof/'gallery_deploy.json')['sha256'])
    data['script']=L.loadfile(proof/'gallery_deploy.json')['js']
    data['sourcePages']={}
    finished={}
    for cert in sorted(proof.glob('gallery_r*.json')):
        old=L.loadfile(cert)
        if old.get('code')!=data['code'] or old.get('source')!=data['source'] or old.get('script',data['script'])!=data['script']:continue
        for name,items in old.get('opened',{}).items():
            finished[name]=(old,cert)
    save=lambda:dump(f,data)
    p=b.new_page(viewport={'width':1510,'height':910})
    p.set_default_timeout(300000)
    try:
        data['lifetime']='permanent'
        p.on('response',received)
        assert p.goto(base,wait_until='domcontentloaded',timeout=420000).ok
        enter(p,data);data['click']=ready(p)
        assert p.reload(wait_until='domcontentloaded',timeout=420000).ok
        data['reload']=ready(p)
        expected=set()
        for group in desc['groups']:
            inst=group['id']
            if filters and inst not in filters:continue
            print('核验',inst,flush=True)
            p.select_option('#sets',inst)
            assert p.locator('#cams option').count()==len(group['cameras'])
            address=targets[inst+'@instance']['url']
            assert p.locator('#instance').evaluate('e=>e.href')==group['url']==address
            data['hrefs'].append(address);expected.add(address)
            for card in group['cameras']:
                key=inst+'@'+card['id']
                p.select_option('#cams',card['id'])
                address=targets[key]['url']
                assert p.locator('#camera').evaluate('e=>e.href')==card['url']==address
                data['hrefs'].append(address);expected.add(address)
                if key in finished:
                    old,cert=finished[key]
                    parts=[a[q]for a in card['pairs']for q in ('photo','render')]+card['details']
                    full=[v['path']for v in parts]
                    links=['/api/media?'+urlencode(dict(path=v['path'],v=v['sha256']))for v in parts]
                    if [a[0]for a in old['opened'][key]]==full and all(old['tested'].get(h)==v['sha256']for h,v in zip(links,parts)):
                        data['opened'][key]=old['opened'][key]
                        data['tested'].update({h:old['tested'][h]for h in links})
                        data['sourcePages'][key]=[cert.name,L.digest(cert)]
                        print('同版已实点',key,flush=True)
                        save();continue
                results=data['opened'][key]=[]
                for i,v in enumerate(card['pairs'],1):
                    p.locator('#directions button:nth-child(%d)'%i).click()
                    assert p.locator('#directions button[aria-pressed=true]').inner_text()==v['label']
                    for j,ref in enumerate([v['photo'],v['render']],1):thumb(p,'#pair button:nth-child(%d)'%j,ref,results,data['tested'])
                assert p.locator('#extras button').count()==len(card['details'])
                for j,ref in enumerate(card['details'],1):thumb(p,'#extras button:nth-child(%d)'%j,ref,results,data['tested'])
                assert p.locator('#status').is_hidden() and p.url==url
                wire.clear();save();print('对照',key,len(results),flush=True)
        assert len(data['hrefs'])==len(expected) and expected=={r['url']for r in targets.values()if not filters or r['inst']in filters}
        for width in (390,820,1550):
            p.set_viewport_size({'width':width,'height':890});ready(p)
        data['ok']=L.digest(gi.dest)==data['source']
        assert data['ok']
    except Exception:
        data['problem']=traceback.format_exc()[-1200:]
        try:data['message']=p.locator('main').inner_text(timeout=2100)[:540]
        except Exception:pass
        raise
    finally:
        data['finished']=datetime.now().astimezone().isoformat()
        save();p.close()
if __name__=='__main__':
    with sync_playwright()as rt:
        b=rt.chromium.launch(channel='chrome',headless=True)
        try:visit(b,sys.argv[1],sys.argv[2:])
        finally:b.close()
