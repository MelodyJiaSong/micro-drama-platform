"""Check the thirteen standalone room and state pages against the inn registry."""
from catalog698 import *
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit,parse_qs
folder=Path('.audit/inn698web').resolve();folder.mkdir(exist_ok=True)
base='http://127.0.0.1:8766'
prefix=base+'/drama?drama=ai_videos%2Fxianjian_retake&'
passed='--accepted'in sys.argv
sample='--sample'in sys.argv
def need(ok,reason):
 if not ok:raise ValueError(reason)
pairs=[(k,c) for k in sorted(STATES) for c in reg['buildings'][k]['cameras']]
if sample:pairs=[('yuhang','bed'),('yuhang','lower'),('yuhang_after','hall')]
results=[]
with sync_playwright() as rt:
 b=rt.chromium.launch(channel="chrome",headless=True)
 tab=b.new_page(viewport={"width":1480,"height":945},device_scale_factor=1)
 tab.set_default_timeout(180000)
 alerts=[];errors=[];responses=[]
 tab.on('pageerror',lambda e:errors.append(str(e)[:120]))
 tab.on('response',lambda r:responses.append(r) if '/api/environment-home?'in r.url else errors.append([r.status,r.url[:100]])if r.status>=400 else None)
 tab.on('download',lambda d:alerts.append(d.suggested_filename))
 tab.add_init_script("""Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async v=>{window.pasted=v}}})""")
 for key,card in pairs:
  responses.clear()
  env=reg['environments'][card]
  state=env if key=='yuhang'else env['variants'][key]
  url=prefix+'deck='+env['deck']+'&id='+card+'&instance='+key
  tab.goto(url,wait_until="domcontentloaded")
  ui=tab.locator('section[aria-label="环境实例"]')
  ui.locator(".er-tile").first.wait_for()
  payload=responses[-1].json()
  need(payload.get('assetOnly')==True and payload.get("shots")==[] and payload['card']==card,'卡片不是独立客栈资产')
  project=payload['projects'][key]
  proof=project.get('fieldReview') or {}
  need(project['blender']['sha256']==state['blender']['sha256'] and project['layout']['sha256']==state['layout']['sha256'],[key,card,'工程或布局版本过期'])
  need(ui.locator('.er-tile').count()==5 and tab.locator('main .pc-shots,main a[href*="seedance-inputs"],main a[href*="view=shots"],main a[download][href*=".blend"]').count()==0,'镜头或重复工程链接')
  need(not ui.locator('video').count() and not proof.get('stills') and not payload.get('previews'),'含影片')
  need(project['state'] in ui.locator('header').first.inner_text() and env['title'] in tab.locator('main').inner_text(),[key,card,'页面定位错'])
  for i,(label,asset)in enumerate(state['views'].items()):
   pic=ui.locator('.er-tile').nth(i).locator('img')
   need(pic.get_attribute('alt')==label and asset['sha256']in pic.get_attribute('src'),[label,card,'视图未更新'])
   ok=pic.evaluate('async e=>{e.loading="eager";await e.decode();return e.naturalWidth>=1280&&e.naturalHeight>=720}')
   need(ok,[card,label,'高清图尺寸不达标'])
  ui.locator('.er-tile').nth(4).click();modal=ui.locator("dialog[open]");modal.wait_for()
  need(modal.locator('img').get_attribute('alt')=='俯视布局','俯视图未能弹窗')
  tab.keyboard.press('Escape')
  if passed:
   need(proof.get('passed') and len(proof['rounds'])>=2 and proof['stats']['anchorCount']==len(project['coords']),[card,key,proof.get("reason")])
   need(all(r['verdict']=='PASS' and r['routes']>=4 and r['retest'] for r in proof['rounds'][-2:]),[card,'末两轮实操'])
   need(bool(proof['stats'].get('adjacentOnly'))==(card in ('lower','annex')),'来源混淆')
   if card=='lower':need(-14<project['coords']['竹笠'][1]<-13.8 and project['coords']['竹笠'][3]>1.6,'外置原点未修正')
   need('复核通过' in ui.inner_text(),'页面复核状态错误')
   if key=='yuhang'and card in ('inn','bed','store'):
    title='院落与门轴'if card=='inn'else '柴房与卧房的暗口'
    panel=ui.locator('section[aria-label="'+title+'"]')
    labels={n:a for n,a in project['survey']['files'].items()if n.startswith(('院落实测 · ','暗口实测 · ','柜体实测 · '))}
    expected={'inn':3,'bed':7,'store':6}[card]
    need(panel.locator('button').count()==len(labels)==expected,[card,'缺少实测图'])
    for tag,asset in labels.items():
     ref=ui.get_by_alt_text(tag,exact=True)
     need(ref.count()==1 and asset['sha256']in ref.get_attribute('src')and ref.evaluate('async node=>{await node.decode();return node.naturalWidth>=1440}'),[tag,'缺图、重复或版本过期'])
     ref.click();modal.wait_for()
     need(modal.locator('img').get_attribute('alt')==tag,[card,tag,'未打开实测图'])
     need(modal.locator('img').evaluate('async image=>{await image.decode();return image.naturalHeight>=810}'),[tag,'未载入大图'])
     tab.keyboard.press('Escape')
    if card=='inn':need('4.12 米' in panel.inner_text() and '院东木桶' in panel.inner_text(),'院落缺标记')
    if card=='bed':need('三屉柜' in panel.inner_text() and '25 厘米' in panel.inner_text(),'缺少三屉操作')
    panel.scroll_into_view_if_needed()
    panel.screenshot(path=folder/(key+'_'+card+'_controls.jpg'),type='jpeg',quality=93)
   need(ui.locator('.er-compare .er-pair img').count()==2,'缺少双列对照')
   for angle in ui.get_by_role('group',name='对照视角').locator('button').all():
    label=angle.inner_text().strip();angle.click()
    pair=ui.locator('.er-pair img')
    need(pair.first.get_attribute('alt')==label+'定装图' and pair.nth(1).get_attribute('alt')==label+'取景模型',label)
    need(pair.nth(1).evaluate('async e=>{await e.decode();return e.naturalWidth>=1100}'),'模型图损坏')
   layer=ui.get_by_role("navigation",name='楼层与通道')
   need(layer.locator('button').count()==proof['stats']['floorSections'],[key,card,'剖面数量'])
   layer.locator('button').first.click();modal.wait_for()
   need(modal.locator('img').evaluate('async e=>{await e.decode();return e.naturalWidth>=1600}'),'剖面尺寸')
   tab.keyboard.press("Escape")
   thumbs=ui.locator('section[aria-label="Blender 机位对照"] img')
   need(thumbs.count()==len(proof['files']),'机位总数')
   for i in range(thumbs.count()):
    need(thumbs.nth(i).evaluate('async e=>{e.loading="eager";await e.decode();return e.naturalWidth>=900}'),'取景图载入失败')
  if card in ('bed','lower','annex','hall','inn','kitchen'):
   tab.set_viewport_size({"width":393,"height":852})
   ui.locator('header').first.scroll_into_view_if_needed()
   box=ui.bounding_box()
   need(box['x']>=-2 and box['x']+box['width']<=396,[key,card,'窄屏越界',box])
   tab.screenshot(path=folder/(key+'_'+card+'_mobile.jpg'),type='jpeg',quality=92)
   tab.set_viewport_size({"width":1480,"height":945})
  if passed and card in ('bed','hall','loft','lower','annex'):
   target=layer.locator("a").first
   link=target.get_attribute('href');q=parse_qs(urlsplit(link).query)
   target.click();cmd=tab.locator('.place-command');cmd.locator('select').wait_for()
   need(tab.locator('main a[download$=".blend"]').count()==1,'整楼下载入口数量')
   need(cmd.locator('option:checked').inner_text().strip()!='请重新选择机位','未找到剖面')
   cmd.get_by_role('button').click();cmd.get_by_role('button',name='已复制').wait_for()
   line=cmd.locator("code").inner_text()
   need(line==tab.evaluate('window.pasted') and line.endswith("'"+key+"' '"+q["camera"][0]+"' "+q["pose"][0].removeprefix('view-')),line)
  results.append(dict(instance=key,card=card,standalone=True,checked=bool(proof.get('passed')),measuredExtras=(len(labels)if passed and key=='yuhang'and card in ('inn','bed','store')else 0),references=5,detailCount=len(proof.get('files',{})),url=url))
  print(key,card,'ok',results[-1]['detailCount'],flush=True)
 b.close()
need(not alerts and not errors,[alerts,errors[:6]])
save(folder/('asset_pages'+('_final' if passed else '_candidate')+'.json'),results)
print('OK',len(results),'pages, zero automatic downloads or broken requests')
