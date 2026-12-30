"""从新浏览器的根目录测试客栈报告。只点左栏，校验重载及最终选中项。"""
from pathlib import Path
import re,sys,json,hashlib,time
from urllib.parse import quote,unquote,urlparse
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent; d=R/'729/nav';d.mkdir(exist_ok=True,parents=True)
base='http://127.0.0.1:8766';drama='ai_videos/xianjian_retake'; art=drama+'/2_世界观人设'
report=art+'/余杭客栈_分项验收.md'
def visit(pw,mode):
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1440,'height':990})
 p.set_default_timeout(120000)
 side=p.locator('nav.sidebar')
 p.goto(base,wait_until='domcontentloaded')
 def node(s):return side.locator('[data-path="'+s+'"]')
 def roots():
  side.wait_for()
  assert side.count()==1
  assert side.locator('[data-nav-root]').evaluate_all('rows=>rows.map(r=>r.dataset.navRoot)')==['Eval Suite','审查单','工作流','AI Videos','_transient']
 def dump(n):
  rows=side.locator('[data-path^="'+drama+'"]').evaluate_all('rows=>rows.map(e=>[e.dataset.path,e.querySelector(".tree-label")?.innerText,e.ariaSelected])')
  (d/(mode+'_'+n+'.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2),'utf8')
  print(n,len(rows),[r for r in rows if '客栈' in r[0]or r[0]==art or r[0]==drama],flush=True)
 def expand(s):
  r=node(s)
  r.wait_for()
  if r.get_attribute('aria-expanded')=='false':r.locator(':scope > button.tree-disclosure').click()
 roots()
 expand('ai_videos');expand(drama)
 side.get_by_text('1_资产库',exact=True).first.wait_for()
 p.wait_for_timeout(750)
 dump('drama')
 if not node(art).count():
  print('NODE',side.get_by_text('2_世界观人设',exact=True).count(),flush=True)
  if not node(report).count():b.close();return
 else:
  expand(art);p.wait_for_timeout(800);dump('art')
 if not node(report).count():
  print('NO FILE',flush=True);b.close();return
 if mode=='discover':b.close();return
 labels=[node(x).locator(':scope > .tree-label').inner_text() for x in (drama,art,report)]
 url=base+'/file/'+quote(report,safe='')
 node(report).locator('.tree-label').click()
 def check():
  roots()
  p.locator('main h1, main h2, main article').first.wait_for()
  assert unquote(p.url)==unquote(url),p.url
  assert node(report).get_attribute('aria-selected')=='true'
  assert side.locator('[role="treeitem"][aria-selected="true"]').count()==1
  text=p.locator('main').inner_text()
  assert '余杭客栈' in text and '原著' in text
  return dict(url=p.url,labels=labels,kind=p.locator('main').get_attribute('data-page-lifetime'),sha256=hashlib.sha256(Path(report).read_bytes()).hexdigest(),links=p.locator('main a').evaluate_all('e=>e.map(a=>[a.innerText,a.href])'))
 p.wait_for_url(url);obj=check()
 p.reload(wait_until='domcontentloaded');node(report).wait_for();assert check()==obj
 p.screenshot(path=d/(mode+'.jpg'),quality=82,type='jpeg')
 (d/(mode+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
 print(obj['url'],labels,obj['kind'],len(obj['links']),flush=True);b.close()
if __name__=='__main__':
 with sync_playwright()as pw:visit(pw,sys.argv[1])

