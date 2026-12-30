"""共用左栏、正文和媒体的浏览器实测。c6 所有正式与历史资料均从人物树访问。"""
from nav129 import *
from playcheck import browser,sync_playwright
import http.client,traceback
from time import monotonic
local=HOST
apiurl=urlsplit(local)
def shell(page):
    nav=page.locator('nav.sidebar')
    nav.wait_for(state='visible')
    roots=nav.locator('[data-nav-root]')
    page.wait_for_function('()=>document.querySelectorAll("nav.sidebar [data-nav-root]").length>=5')
    expected=['Eval Suite','审查单','工作流','AI Videos','_transient']
    assert roots.evaluate_all('es=>es.map(e=>e.dataset.navRoot)')==expected
    assert nav.count()==1 and not page.locator('main :is(.gc-sidebar,.shop-sellers,.map-regions-tree,.gm-list,.asset-lib aside,[data-nav-root],nav.sidebar)').count()
    return nav
def inspect(page,row):
    p=ROOT/row['file']
    assert page.url==local+row['href'],page.url
    main=page.locator('main')
    if p.suffix=='.md':
        if p in covers and covers[p] in SKILLS:
            main.locator('article.motion-review .motion-compare video').first.wait_for(timeout=180000)
        main.locator('.markdown-view h1, .markdown-view h2, .markdown-view p').first.wait_for()
        a=main.locator('.markdown-view').last
        j=a.evaluate('''e=>({title:e.querySelector('h1,h2')?.innerText||e.innerText.slice(0,42),len:e.innerText.length,links:[...e.querySelectorAll('a')].map(x=>x.href),broken:[...e.querySelectorAll('.broken-link, [title*="Broken link"], [title*="outside the exposed"]')].map(x=>x.innerText||x.title),pictures:e.querySelectorAll('img').length})''')
        assert j['len']>35 and not j['broken'],str(j['broken'])[:230]
        expected={uri(u)for _,u in urls(p)if u.startswith('http')}
        actual={uri(u)for u in j['links']if u.startswith('http')}
        j['linked']=len(j['links'])
        j['lost']=list(expected-actual)
        j['added']=list(actual-expected)
        del j['links']
        assert not j['lost'],str(j['lost'][:3])
        if j['pictures']:
            images=a.locator('img')
            # The site mounts the official card after the markdown. Resolve the current node
            # again each time we scroll, including after a live reload of the same page.
            try:
                page.wait_for_function("""expected=>{
                  const root=[...document.querySelectorAll('main .markdown-view')].at(-1);
                  if(!root)return false;
                  const imgs=[...root.querySelectorAll('img')];
                  if(imgs.length!==expected)return false;
                  const deferred=imgs.find(e=>!e.complete&&e.loading==='lazy');
                  if(deferred)deferred.scrollIntoView({block:'center',behavior:'instant'});
                  return imgs.every(e=>e.complete&&e.naturalWidth>0);
                }""",arg=j['pictures'],timeout=240000,polling=240)
            except Exception as err:
                bad=images.evaluate_all("els=>els.filter(e=>!e.complete||!e.naturalWidth).map(e=>[e.complete,e.alt,e.currentSrc.slice(-107)])")
                raise AssertionError(('缩图未读到',len(bad),bad[:3]))from err
            a.locator('h1,p').first.evaluate("e=>e.scrollIntoView({block:'start',behavior:'instant'})")
        return j
    if p.suffix=='.zip':
        a=main.locator('.media-view a[download]')
        a.wait_for(state='visible')
        assert a.get_attribute('download')==p.name
        assert parse_qs(urlsplit(a.get_attribute('href')).query)['path']==[row['file']]
        with page.expect_download(timeout=150000)as event:a.click()
        down=event.value
        assert down.failure() is None and digest(down.path())==digest(p)
        return dict(filename=down.suggested_filename,bytes=p.stat().st_size,download=digest(p))
    if p.suffix in ['.jpg','.jpeg','.png','.webp']:
        pic=main.locator('.media-image-surface img').first
        pic.wait_for(state='visible')
        pic.evaluate('e=>e.decode()')
        j=pic.evaluate('e=>({src:e.currentSrc,width:e.naturalWidth,height:e.naturalHeight})')
        assert j['width']>0 and j['height']>0,j
    else:
        assert p.suffix in ['.mp3','.mp4','.wav','.m4a']
        t='video' if p.suffix=='.mp4'else'audio'
        player=main.locator('.media-view '+t).first
        player.wait_for(state='visible')
        page.wait_for_function('q=>{const v=document.querySelector(q);return v&&v.readyState>=1 && v.duration>0}',arg='main .media-view '+t)
        j=player.evaluate('e=>({src:e.currentSrc,duration:e.duration,width:e.videoWidth,height:e.videoHeight,error:e.error?.message||""})')
        assert j['duration']>0 and not j['error']
        if t=='video':
            assert j['width']>0 and j['height']>0
            player.evaluate('v=>{v.pause();v.muted=true;v.currentTime=v.duration*.42}')
            page.wait_for_function('()=>{const v=document.querySelector("main .media-view video");return !v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-v.duration*.42)<.15}')
            j['seek']=player.evaluate('v=>v.currentTime')
    assert parse_qs(urlsplit(j.pop('src')).query)['path']==[row['file']]
    return j

