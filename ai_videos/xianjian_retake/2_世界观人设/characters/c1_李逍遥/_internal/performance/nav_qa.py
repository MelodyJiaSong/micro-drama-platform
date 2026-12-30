"""Validate the ordinary management site with a clean, isolated Chrome session."""
from web_qc import *
from navigation import index,role,drama
from check_publication import records
import traceback,time,subprocess
from urllib.parse import quote
def href(target):return '/file/'+quote(target.relative_to(repo).as_posix(),safe='')
def route(target):return base+href(target)
def rel(target):return target.relative_to(repo).as_posix()
def chrome(app):
    browser=session(app)
    tab=browser.new_page(viewport={'width':1550,'height':1035},locale='zh-CN')
    tab.set_default_timeout(280000)
    tab.set_default_navigation_timeout(280000)
    tab.on('requestfailed',lambda q: print('网页请求',q.failure,q.url[:155],flush=True)
           if q.failure!='net::ERR_ABORTED' else None)
    tab.on('response',lambda x: print('网页响应',x.status,x.url[:155],flush=True)
           if x.status>=400 else None)
    return browser,tab
def header(tab):
    nav=tab.locator("nav.sidebar")
    nav.wait_for()
    assert nav.count()==1
    assert nav.locator("[data-nav-root]").evaluate_all("es=>es.map(e=>e.dataset.navRoot)")==['Eval Suite','审查单','工作流','AI Videos','_transient']
def at(tab,src):
    header(tab)
    item=tab.locator('nav.sidebar [data-path="'+rel(src)+'"]')
    item.wait_for(state='visible')
    tab.wait_for_function("""s=>[...document.querySelectorAll('nav.sidebar .tree-active')].some(e=>e.dataset.path===s)""",arg=rel(src))
    assert item.count()==1 and item.get_attribute('data-page-lifetime')=='permanent'
    assert tab.locator('nav.sidebar .tree-active').count()==1
    tab.wait_for_function("""() => {
      const nav=document.querySelector('nav.sidebar');
      const row=nav?.querySelector('.tree-active');
      if(!row)return false;
      const n=nav.getBoundingClientRect(),r=row.getBoundingClientRect();
      return r.bottom<=Math.min(innerHeight,n.bottom)+1 && r.top>=Math.max(0,n.top)-1
        && r.right>n.left && r.left<n.right;
    }""",timeout=110000)
    return item.inner_text()
def coverage(v,out,expected):
    first=role/'c1_李逍遥.md'
    go(v,route(first));at(v,first)
    nav=v.locator('nav.sidebar')
    basepath=rel(drama)+'/stages/continuity/library/角色/c1'
    # React mounts children on expansion. Click real disclosure buttons down each sub-tree,
    # close it once measured, so even very large evidence trees stay bounded.
    tree=v.evaluate(r"""async path=>{
      const nav=document.querySelector('nav.sidebar');
      const get=p=>nav.querySelector('[data-path="'+CSS.escape(p)+'"]');
      const frame=()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)));
      const set=(start,open)=>{
        if(start?.getAttribute('aria-expanded')===String(!open)){
          const arrow=start.querySelector(':scope > button.tree-disclosure');
          if(!arrow)throw Error('no disclosure '+start.dataset.path);
          arrow.click();return 1;
        }return 0;
      };
      function under(row){
        let el=row.closest('[role=treeitem]');
        const all=[];
        const level=Number(el.getAttribute('aria-level'));
        for(let n=el.nextElementSibling;n;n=n.nextElementSibling){
          const x=n.matches('[role=treeitem]')?n:n.querySelector('[role=treeitem]');
          if(!x || Number(x.getAttribute('aria-level'))<=level)break;
          all.push(x);
        }
        return all;
      }
      const paths=[], opened=[], folders=[];
      async function record(key,depth){
        const row=get(key);if(!row)throw Error('lost '+key);
        if(row.dataset.pageLifetime==='permanent')paths.push([row.dataset.path,row.innerText.trim().slice(0,80)]);
        if(!row.hasAttribute('aria-expanded'))return;
        if(set(row,true)){opened.push(key);await frame();}
        folders.push(key);
        if(depth<2){
          const children=under(get(key)).filter(e=>Number(e.getAttribute('aria-level'))===Number(row.getAttribute('aria-level'))+1);
          for(const ch of children)await record(ch.dataset.path,depth+1);
        }else{
          for(let count=0;count<18;count++){
            const next=under(get(key)).filter(e=>e.getAttribute('aria-expanded')==='false');
            if(!next.length)break;
            for(const r of next)set(r,true);
            await frame();
          }
          for(const r of under(get(key))){
            if(r.dataset.pageLifetime==='permanent') paths.push([r.dataset.path,r.innerText.trim().slice(0,80)]);
            if(r.hasAttribute('aria-expanded'))folders.push(r.dataset.path);
          }
        }
        if(depth && set(get(key),false))await frame();
      }
      await record(path,0);
      return {paths,opened,folders};
    }""",basepath)
    rows=[r[0]for r in tree['paths']]
    from collections import Counter
    absent=sorted(expected-set(rows))
    duplicates=[x for x,n in Counter(rows).items() if x in expected and n!=1]
    write(out,'实际展开路径.json',tree)
    verdict=dict(count=len(expected),covered=len(expected.intersection(rows)),folders=len(tree['folders']),missing=absent,repeated=duplicates)
    write(out,'左栏覆盖.json',verdict)
    print('左栏实测',str(verdict)[:550],flush=True)
    return not absent and not duplicates

def check_card(v,a,card,out,first):
    name=card['id']
    unit=a.parent
    # Use the actual landing page and role hierarchy on the first key. Navigate every card via its real link.
    if first:
        go(v,route(unit.parent/'README.md'))
        at(v,unit.parent/'README.md')
    target=v.locator('nav.sidebar [data-path="'+rel(a)+'"]')
    if not target.count():
        basepath=rel(drama)+'/stages/continuity/library/角色/c1/documents/'+unit.parent.name
        v.locator('nav.sidebar [data-path="'+basepath+'"] button.tree-disclosure').first.click()
    target.locator('.tree-label').click()
    v.wait_for_url(route(a))
    screen=v.locator('main .motion-review')
    screen.locator('h1').get_by_text(card['name'],exact=True).wait_for()
    at(v,a)
    v.reload(wait_until='domcontentloaded')
    title=at(v,a)
    screen.locator('h1').get_by_text(card['name'],exact=True).wait_for()
    assert screen.locator('a').count()>3
    assert screen.locator('video').count()==3,screen.inner_text()[:150]
    v.wait_for_function("()=>[...document.querySelectorAll('.motion-review video')].every(e=>!e.error&&e.readyState>=1&&e.duration>0)")
    if card['lead']:
        v.wait_for_function("()=>document.querySelector('.motion-review img')?.naturalWidth>0")
    md=v.locator('main .markdown-view')
    md.first.wait_for(state='attached')
    assert md.count()==1,('markdown elements',md.count())
    broken=md.locator('.broken-link').evaluate_all("xs=>xs.map(x=>[x.outerHTML.slice(0,240),x.textContent.slice(0,120)])")
    assert not broken,broken[:6]
    details=screen.locator('.motion-photos')
    assert details.count()
    labels=screen.locator('a[href^="/file/"]').evaluate_all("xs=>xs.map(e=>decodeURIComponent(e.getAttribute('href').slice(6)))")
    assert all((repo/t).is_file() for t in labels)
    speed=screen.get_by_label('对照速度')
    speed.select_option('0.5')
    play=screen.locator('.motion-start')
    play.click()
    v.wait_for_function("()=>document.querySelector('.motion-transport input').valueAsNumber>0")
    if play.inner_text()=='暂停':play.click()
    times=screen.locator('.motion-compare video').evaluate_all("xs=>xs.map(e=>[e.duration,e.playbackRate,e.videoWidth,e.videoHeight])")
    assert abs(times[0][0]-times[1][0])<.001 and all(r[1:]==[.5,1920,1080]for r in times),times
    control=screen.locator('input[type=range]')
    control.focus();control.press('Home')
    screen.get_by_role('button',name='下一帧',exact=True).click()
    v.wait_for_function("()=>[...document.querySelectorAll('.motion-compare video')].every(e=>e.paused&&!e.seeking&&Math.abs(e.currentTime-.02)<.004)")
    if first:v.screenshot(path=str(out/(name+'桌面.png')))
    moments=card.get('moments') or {}
    buttons=screen.locator('.motion-beats button')
    assert buttons.count()==len(moments)>0,(buttons.count(),moments)
    jump=sorted(map(int,moments))[len(moments)//2]
    beat=buttons.filter(has_text=re.compile('^U'+str(jump)+r'\s'))
    assert beat.count()==1 and moments[str(jump)] in beat.inner_text()
    beat.click()
    v.wait_for_function("""j=>[...document.querySelectorAll('.motion-compare video')].every(
       e=>e.paused&&!e.seeking&&Math.abs(e.currentTime-j/50)<.004)""",arg=jump)
    assert beat.get_attribute('aria-pressed')=='true'
    details.locator('summary').click()
    rows=details.locator('.motion-grid a').count()
    view=details.get_by_label('全部视角')
    if view.locator('option').count()>1:view.select_option(index=1)
    now=details.locator('.motion-grid a').count()
    assert 0<now<=rows
    details.get_by_text('重置',exact=True).click()
    assert details.locator('.motion-grid a').count()==rows
    scripts=v.locator('script[type=module][src]').evaluate_all('xs=>xs.map(x=>x.src)')
    assert scripts
    return dict(path=rel(a),card=card['name'],label=title,version=card['version'],files=labels,passed=True,frame=1,speed=.5,pair=times,images=rows,filter=now,ui=scripts,jump=jump,beats=len(moments),onScreen=True)
def main(tag,mode,ids):
    data=json.loads(index.read_bytes())[role.name]
    if mode not in ('cards','tree'):
        raise ValueError('请使用 tree 或 cards')
    ids={'k'+x if x.isdecimal() else x for x in ids}
    live={card['id'] for card in data['cards'].values()}
    if mode=='cards' and (not live or ids-live):
        raise ValueError(('动作卡不存在',sorted(ids-live)))
    rows=records(data)
    expected={rel(drama/(x if isinstance(x,str)else x[0]))for x in rows}
    out=home/'web'/tag;out.mkdir(exist_ok=True,parents=True)
    errors={}
    with sync_playwright()as engine:
        b,v=chrome(engine)
        v.on('pageerror',lambda e:print('browser',str(e)[:164],flush=True))
        try:
            if mode=='tree':return coverage(v,out,expected)
            seen=set()
            for key,card in data['cards'].items():
                if ids and card['id'] not in ids:continue
                area='skills' if int(card['id'][1:])<2000 else 'actions'
                file=role/area/key/(key+'.md')
                try:
                    report=check_card(v,file,card,out,area not in seen)
                    # The actor may receive new signed attachments while a long run
                    # is in progress. Check the current published version as well.
                    current=json.loads(index.read_bytes())[role.name]
                    latest={rel(drama/(x if isinstance(x,str)else x[0]))for x in records(current)}
                    assert current['cards'][key]['version']==card['version']
                    orphaned=set(report['files'])-latest
                    assert not orphaned,sorted(orphaned)[:5]
                    seen.add(area)
                    report['manifest']=sha(file.parent/'Unity'/card['version']/'SHA256SUMS')
                    report['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
                    write(out,card['id']+'.json',report)
                    print(key,'通过',report['images'],'images',flush=True)
                except Exception as exc:
                    errors[key]=str(exc)[:412]
                    traceback.print_exc()
                    v.screenshot(path=str(out/(card['id']+'-核查.png')))
                    seen.clear()
                    if len(errors)>=2:break
        finally:b.close()
    if errors:write(out,'问题.json',errors)
    return not errors
if __name__=='__main__':raise SystemExit(0 if main(sys.argv[1],sys.argv[2],sys.argv[3:])else 2)
