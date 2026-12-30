"""真实管理应用的角色入口与文件阅读器核查。只操作当前浏览器上下文。"""
from webwalk import *
from urllib.parse import quote,parse_qs,urlsplit
from state import SKILLS,PLAYS
import re
library=HOST+'/asset-library?drama=xianjian_retake&category='+quote('角色')
def bars(pg):
    rows=pg.locator('nav.sidebar .tree-active,nav.sidebar [aria-current="page"]')
    return [(n.inner_text()[:72],n.get_attribute('data-path'))for n in rows.all()if n.is_visible()]
def probe(pg,snap,path):
    pg.goto(library,wait_until='domcontentloaded')
    search=pg.get_by_role('searchbox',name='搜索当前类别')
    search.wait_for(timeout=125000)
    search.fill('醉道士')
    pg.locator('.asset-matches a').filter(has_text=re.compile('醉道士.*c6$')).first.click()
    pg.locator('.asset-main figure').first.wait_for()
    pg.wait_for_timeout(800)
    print('进入',unquote(pg.url),bars(pg),flush=True)
    print('入口',pg.locator('nav.sidebar').inner_text().split('醉道士')[0][-370:],flush=True)
    snap('lib')
    p=pg.locator('.asset-layout article button[aria-pressed]').filter(has_text='base-01').first
    p.click()
    pg.wait_for_url('**/*pack=c6_base-01*')
    address=pg.url
    pg.reload(wait_until='domcontentloaded')
    pg.locator('.asset-main figure').first.wait_for()
    pg.wait_for_timeout(1800)
    assert pg.url==address
    print('造型',unquote(pg.url),bars(pg),flush=True)
    print('五项',pg.locator('.asset-layout article').inner_text()[:355],flush=True)
    snap('pack')
    for index in range(5):
        pg.locator('.asset-main figure button').nth(index).click()
        dialog=pg.locator('dialog[open]')
        dialog.wait_for()
        if index==4:
            dialog.locator('audio').first.wait_for(state='attached')
            item=dialog.locator('audio').first
            item.evaluate('v=>{v.muted=true;v.preload="metadata";v.load()}')
            pg.wait_for_function('()=>document.querySelector("dialog[open] audio")?.duration>0')
            print('声样元数据',item.evaluate('e=>e.duration'),flush=True)
        else:
            item=dialog.locator('img').first
            pg.wait_for_function('()=>document.querySelector("dialog[open] img")?.naturalWidth>0')
            print('大图',index,item.evaluate('e=>[e.naturalWidth,e.naturalHeight]'),flush=True)
        dialog.get_by_role('button',name=re.compile('关闭')).first.click()
    a=pg.locator('.asset-layout article a').filter(has_text='试镜、对白与参考资料')
    if a.count():
        a.first.click()
        pg.wait_for_timeout(3000)
        snap('cast')
        print('选角',unquote(pg.url),bars(pg),pg.locator('main').inner_text()[:220],flush=True)
        print('技能节点',[(k,pg.locator('nav.sidebar').get_by_text(k,exact=False).count())for k in SKILLS],flush=True)
def readpages(pg,snap,path):
    for f in [C/'c6_醉道士.md',C/'behavior.md',C/'skills/README.md',C/'交付核对.md',C/'C6Motion/README.md',head('k6001'),head('a613')]:
        pg.goto(web(f),wait_until='domcontentloaded')
        pg.wait_for_selector('main .markdown-view h1',timeout=95000)
        pg.wait_for_timeout(1250)
        mv=pg.locator('main .markdown-view')
        name=f.parent.name+'_'+f.stem
        snap(name)
        data=mv.locator('[title*="Broken link"], .broken-link, [title*="tree:"]').evaluate_all('es=>es.map(e=>e.title||e.innerText)')
        print(f.name,pg.locator('main').first.get_attribute('data-page-lifetime'),bars(pg),'href',mv.locator('a').count(),'broken',len(data),str(data)[:135],flush=True)
        if mv.locator('a').count():print('first',mv.locator('a').first.get_attribute('href'),flush=True)
def main():
    mode=sys.argv[1] if len(sys.argv)>1 else 'both'
    tag=sys.argv[2] if len(sys.argv)>2 else datetime.datetime.now().strftime('%H%M%S')
    if mode in ['both','reader']:walk('reader'+tag,readpages)
    if mode in ['both','lib']:walk('lib'+tag,probe)
if __name__=='__main__':main()
